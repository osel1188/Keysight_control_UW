
import pyvisa as visa
import numpy as np
import time
import keyboard
import threading
import os
import sys
import datetime
def listen_keys():

    while True:


        if keyboard.is_pressed('end'):
            print("\033[33m[end] Quit!\033[0m")

            print("\033[1;31mURGENT_EMERGENCY_STOP_TRIGGERED\033[0m")
            print("\033[1;31mExiting....\033[0m")
            EDU_Master.write(':OUTPut%d:STATe %d' % (OUTPut_num_, False))
            EDU_Master.write(':OUTPut%d:STATe %d' % (OUTPut_num_2, False))


            time.sleep(0.5)
            EDU_Master.clear()
            EDU_Master.write('SYSTem:BEEPer:IMMediate')

            EDU_Master.write('*WAI')
            EDU_Master.close()

            os._exit(0)
            break
        time.sleep(0.1)  # nemazat


if __name__ == "__main__":
    
    ## HERE parameters to modify
    #############################################
    duration = 5  # duration of the rampUp/Down - seconds 
    # conditions in form of [[freq1 [Hz], freq2 [Hz],amp [mA - peak to peak]]]
    # each condition has defined number of the intrena cycles - repetities - [inter_cyc = 5] - each condition will be repeated 5 times
    # for STOP press END 

    conditions = [[8000,8130,2],[4000,4130,4]]
    Stim_dur = 55       # duration of the stimulation [sec]
    nStim_dur = 55      # duration of the block between stimulations  [sec]
    inter_cyc = 5       # number of repeats 

    #############################################

    

    OUTPut_num_=1
    state=True
    OUTPut_num_2=2
    now = datetime.datetime.now()


# Start keyboard listener in a separate thread
    listener = threading.Thread(target=listen_keys, daemon=True)
    listener.start()
    rm = visa.ResourceManager()

    EDU_Master = rm.open_resource('USB0::0x2A8D::0x8D01::CN61310059::0::INSTR')  # 'USB0::0x2A8D::0x8D01::[PUT SERIAL NUBER HERE]::0::INSTR'
    EDU_Master.write('*WAI')                                                     # Applying all the setting 
    EDU_Master.clear()


    EDU_Master.write('*WAI')                                                                                    


    time.sleep(1)
    print("KeySights Connected")

    EDU_Master.write(':SOURce1:APPLy:SINusoid 9000,0')                           # Set the channel one to the SINusidal 9000 Hz 
    EDU_Master.write(':SOURce2:APPLy:SINusoid 9130,0')                           # Set the channel one to the SINusidal 9000 Hz 
    EDU_Master.write('*WAI')

    # ---- MASTER - OUTPUT 1 ----
    EDU_Master.write(':OUTPut1:STATe OFF')                                       # Set channel one to the OFF state
    EDU_Master.write(':OUTPut1:LOAD INFinity')                                   # Set channel one to the HiZ impedance output
    # ---- MASTER - SOURCE 1 ----
    EDU_Master.write(':SOURce1:FUNCtion SIN')                                    # Set channel one to the SINUS Wave
    EDU_Master.write(':OUTPut2:STATe OFF')
    EDU_Master.write(':OUTPut2:LOAD INFinity')                                   # Set channel two to the HiZ impedance output
    # ---- MASTER - SOURCE 2 ----
    EDU_Master.write(':SOURce2:FUNCtion SIN')                                   # Set channel two to the SINUS Wave
    time.sleep(1)   # NEMAZAT

    # Make sure outputs are initially off
    EDU_Master.write(':OUTPut1:STATe OFF')
    EDU_Master.write(':OUTPut2:STATe OFF')

    time.sleep(1)

    EDU_Master.write('*WAI')

    time.sleep(0.5)

    print("\033[95m🔬 Amplitude vectors aligned. Stimulation system standing by.\033[0m")

    EDU_Master.write(':SOURce1:VOLTage %G' % 0.1)                               # Set voltage for ch1 and ch2 to 0.1 -- Just small value 
    EDU_Master.write(':SOURce2:VOLTage %G' % 0.1)
  

    current_values = [float(EDU_Master.query('SOUR1:VOLT?')),                   # Chech for both channes what is their value 
                      float(EDU_Master.query('SOUR2:VOLT?'))]


    EDU_Master.write(':OUTPut1:STATe ON')                                       # Set ch1 and ch2 to ON state
    EDU_Master.write(':OUTPut2:STATe ON')
    EDU_Master.write(':SOURce1:VOLTage:LIMit:HIGH %G' %  2.0)                   # Set limits for both channels
    EDU_Master.write(':SOURce1:VOLTage:LIMit:LOW %G' % -2.0)
    EDU_Master.write(':SOURce2:VOLTage:LIMit:HIGH %G' % 2.0)
    EDU_Master.write(':SOURce2:VOLTage:LIMit:LOW %G' %  -2.0)
    EDU_Master.write(':SOURce1:VOLTage:LIMit:STATE %G' % 1)
    EDU_Master.write(':SOURce2:VOLTage:LIMit:STATE %G' % 1)


    EDU_Master.write('*WAI')

    time.sleep(0.5)
    start_check_list = list()
    
   


    step = [0,0]
    spinner = ['◜', '◝', '◞', '◟']
    numberOf100msTimeSteps = duration * 10
    CURRENTVOLTAGE = [0,0]
    Devs = [EDU_Master]


    check_of_input = input(f"You are about to start stimualtion with {len(conditions)}    [y/n]")
    start_check_list.append(check_of_input)
    
    Start = input("Launch STIMULATION [y/n]:    ")
    start_check_list.append(Start)

    
    if all(item == "y" for item in start_check_list):
        EDU_Master.write('*TRG')
        start=time.time()
        counter = 0
        for con in conditions:
                endAmplitude = [con[2], con[2]]

                for i in range(0,len(step)):
                        step[i] = (endAmplitude[i]-CURRENTVOLTAGE[i])/numberOf100msTimeSteps
                EDU_Master.write(f':SOURce1:APPLy:SINusoid {con[0]},0')
                EDU_Master.write(f':SOURce2:APPLy:SINusoid {con[1]},0')
                counter += 1
                print(f"starting with condition {counter} and folowing parameters: [freq1, freq2, amp]  {con}")
                now = datetime.datetime.now()
                print(f"t = {now.time()}")
                subsec = 0
                while subsec <= inter_cyc-1:
                        print(f"subsection@{subsec} condition: @{counter}")
                        subsec +=1
                        for i in range(0,numberOf100msTimeSteps):
                                sys.stdout.flush()
                                sys.stdout.write(f'\r Ramping .....   {spinner[i%4]}')
                                for j in range(0, len(step)):
                                        CURRENTVOLTAGE[j] += step[j]
                                        CURRENTVOLTAGE[j] = round(CURRENTVOLTAGE[j],3)
                                        # print(CURRENTVOLTAGE)
                                        if CURRENTVOLTAGE[j] <= 0:
                                                CURRENTVOLTAGE[j] = 0

                                        if j == 0 :
                                                Devs[0].write(':SOURce1:VOLTage %G' % CURRENTVOLTAGE[j])
                                        elif j == 1:
                                                Devs[0].write(':SOURce2:VOLTage %G' % CURRENTVOLTAGE[j])

                                time.sleep(0.1)
                        print("\033[38;5;82mRAMP DONE ✔\033[0m")
                        now = datetime.datetime.now()
                        EDU_Master.write('*TRG')
                        EDU_Master.write('*WAI')
                        print(f"t = {now.time()}")

                        time.sleep(Stim_dur)
                        check_val = CURRENTVOLTAGE
                        CURRENTVOLTAGE = [float(EDU_Master.query('SOUR1:VOLT?')),
                                float(EDU_Master.query('SOUR2:VOLT?'))]
                        if np.allclose(CURRENTVOLTAGE, check_val):
                                print("ALL OK")
                        else:
                                print("panic")
                                print(f"the rampued up: {check_val}")
                                print(f"Obtained: {CURRENTVOLTAGE}")
                        now = datetime.datetime.now()
                        print(f"t = {now.time()}")
                        for i in range(0,numberOf100msTimeSteps):
                                sys.stdout.flush()
                                sys.stdout.write(f'\r Ramping .....   {spinner[i%4]}')
                                for j in range(0, len(step)):
                                        CURRENTVOLTAGE[j] -= step[j]
                                        CURRENTVOLTAGE[j] = round(CURRENTVOLTAGE[j],3)
                                        # print(CURRENTVOLTAGE)
                                        if CURRENTVOLTAGE[j] <= 0:
                                                CURRENTVOLTAGE[j] = 0

                                        if j == 0 :
                                                Devs[0].write(':SOURce1:VOLTage %G' % CURRENTVOLTAGE[j])
                                        elif j == 1:
                                                Devs[0].write(':SOURce2:VOLTage %G' % CURRENTVOLTAGE[j])

                                time.sleep(0.1)
                        print("One cycle down _ 1 minute NO-STIM")
                        now = datetime.datetime.now()
                        print(f"t = {now.time()}")
                        time.sleep(nStim_dur)
                        now = datetime.datetime.now()
                        print(f"t = {now.time()}")


        stop = time.time()
        print("\n")
        print(f"ToR__{stop-start}")


        EDU_Master.clear()

        print("Exiting")

        EDU_Master.write('SYSTem:BEEPer:IMMediate')


        EDU_Master.write('*WAI')

        time.sleep(0.15)
        EDU_Master.write('SYSTem:BEEPer:IMMediate')

        EDU_Master.write('*WAI')


        EDU_Master.write(':OUTPut1:STATe 0')
        EDU_Master.write(':OUTPut2:STATe 0')


        time.sleep(1)
        EDU_Master.close() 
    else:
        print("Abording STIM .... ")
        EDU_Master.write(':OUTPut%d:STATe %d' % (OUTPut_num_, False))
        EDU_Master.write(':OUTPut%d:STATe %d' % (OUTPut_num_2, False))


        time.sleep(0.5)
        EDU_Master.clear()
        EDU_Master.write('SYSTem:BEEPer:IMMediate')

        EDU_Master.write('*WAI')
        EDU_Master.close()
           