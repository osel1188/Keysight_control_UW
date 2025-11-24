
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



def ramp(Devs,endAmplitude,duration):
    
    step = [0,0] 
    spinner = ['◜', '◝', '◞', '◟']

    numberOf100msTimeSteps = duration * 10


    for i in range(0,len(step)):
   
        step[i] = (endAmplitude[i]-CURRENTVOLTAGE[i])/numberOf100msTimeSteps
        
    
    start=time.time()
    for i in range(0,numberOf100msTimeSteps):
        
        sys.stdout.flush()
        sys.stdout.write(f'\r Ramping .....   {spinner[i%4]}')
        for j in range(0,len(step)):
                
            CURRENTVOLTAGE[j] += step[j]
            if CURRENTVOLTAGE[j] <= 0:
                CURRENTVOLTAGE[j] = 0
            
            if j == 0 :
                Devs[0].write(':SOURce%d:VOLTage %G' % (1, CURRENTVOLTAGE[j]))
            elif j == 1:
                Devs[0].write(':SOURce%d:VOLTage %G' % (2, CURRENTVOLTAGE[j]))
            elif j == 2:
                Devs[1].write(':SOURce%d:VOLTage %G' % (1, CURRENTVOLTAGE[j]))
            elif j == 3:
                Devs[1].write(':SOURce%d:VOLTage %G' % (2, CURRENTVOLTAGE[j]))
           
      
        time.sleep(0.1)

    stop = time.time()

    print("\n")
    print(f"ToR__{stop-start}")
   

def send_command(input, which_one):
    EDU_Master.write('*WAI')
    #EDU_Slave_1.write('*WAI')

    #if which_one == 'slave':
        #EDU_Slave_1.write(input)
    if which_one == 'master':
        EDU_Master.write(input)
    


def DevSet(O_device):
    #Parameters
    function='SIN'
    ohms='INFinity'
    num_cycles = 'INFinity'
    # setting output load to InF
    for i in [1,2]:
        O_device.write(':OUTPut%d:LOAD %s' % (i, ohms))
        
        O_device.write(':SOURce%d:FUNCtion %s' % (i, function))
        
        O_device.write(':SOURce%d:BURSt:NCYCles %s' % (i, num_cycles))
        
        O_device.write(':SOURce%d:BURSt:STATe %d' % (i, True)) 
              # Enable burst mode
        O_device.write(f':SOURce{i}:BURSt:MODE TRIGgered')        # Triggered burst mode
        
        O_device.write(':SOURce%d:BURSt:PHASe %G' % (i, 0))
     
        
        # Make sure outputs are initially off
        O_device.write(f':OUTPut{i}:STATe OFF')
        #O_device.write(':SOURce%d:VOLTage:COUPle:STATe %d' % (i, 1))

if __name__ == "__main__":
    # Start keyboard listener in a separate thread
     ## HERE parameters to modify
    #############################################
    duration = 5  # duration of the rampUp/Down - seconds 
    # conditions in form of [[freq1 [Hz], freq2 [Hz],amp [mA - peak to peak]]]
    # each condition has defined number of the intrena cycles - repetities - [inter_cyc = 5] - each condition will be repeated 5 times
    # for STOP press END 

    conditions = [[8000,8130,2],[4000,4130,4]]
    Stim_dur = 5       # duration of the stimulation [sec]
    nStim_dur = 5      # duration of the block between stimulations  [sec]
    inter_cyc = 5       # number of repeats 

    #############################################

    

    OUTPut_num_=1
    state=True
    OUTPut_num_2=2
    now = datetime.datetime.now()

    '''
    EDU_Master.write('SYSTem:BEEPer:IMMediate')
    #EDU_Slave_1.write('SYSTem:BEEPer:IMMediate')
    EDU_Master.write('*WAI')
    #EDU_Slave_1.write('*WAI')
    
    time.sleep(0.15)
    EDU_Master.write('SYSTem:BEEPer:IMMediate')
    #EDU_Slave_1.write('SYSTem:BEEPer:IMMediate')
    '''


    listener = threading.Thread(target=listen_keys, daemon=True)
    listener.start()


    SOURce_num_=1
    SOURce_num_2=2
    OUTPut_num_=1
    state=True
    OUTPut_num_2=2
    CURRENTVOLTAGE = [0,0,0,0]

    #Cond = str(input("put SHAM or STIM::\n ->")).upper().strip()
    rm = visa.ResourceManager()

    EDU_Master = rm.open_resource('USB0::0x2A8D::0x8D01::CN61310059::0::INSTR')
    #EDU_Slave_1 = rm.open_resource('USB0::0x2A8D::0x8D01::CN61140040::0::INSTR')



    EDU_Master.clear()
    #EDU_Slave_1.clear()

    EDU_Master.write('*WAI')
    #EDU_Slave_1.write('*WAI')

    time.sleep(1)


    print("KeySights Connected")


    #EDU_Slave_1.write(':SOURce%d:APPLy:SINusoid %s,%s' % (SOURce_num_, 7000, 0))
    #EDU_Slave_1.write(':SOURce%d:APPLy:SINusoid %s,%s' % (SOURce_num_2, 7130, 0))
    

    print(print("\033[38;5;220;48;5;18m Please insert measured reference voltage for each Channel for +- 2mA \033[0m"))
    #Ach1 = np.abs(float(input("\033[38;5;27mCHANNEL 1: \n     ->       \033[0m")))
    #Ach2 = np.abs(float(input("\033[38;5;27mCHANNEL 2: \n     ->       \033[0m")))
    # Ach3 = np.abs(float(input("\033[38;5;27mCHANNEL 3: \n     ->       \033[0m")))
    # Ach4 = np.abs(float(input("\033[38;5;27mCHANNEL 4: \n     ->       \033[0m")))
    amplitudesCHeck = [amp[2] for amp in conditions]
    print(amplitudesCHeck)
    if any(x > 8 for x in amplitudesCHeck):
        print("\033[1;31mSafety____protocol__TRIGGER\033[0m")
        print("\033[1;31mAmplitude reference Exceed safety limit\033[0m")
        print("Exiting....")
        os._exit(0)

    #for O_device in [EDU_Master,EDU_Slave_1]:
    for O_device in [EDU_Master]:
        for i in [1,2]:
            O_device.write(f':OUTPut{i}:STATe OFF')


    DevSet(EDU_Master)
    #DevSet(EDU_Slave_1)


    EDU_Master.write(f':TRIGger{1}:SOURce BUS') 
    EDU_Master.write(f':TRIGger{2}:SOURce BUS')
    #ime.sleep(1)
    EDU_Master.write(':OUTPut%d:TRIGger:STATe %d' % (1, True))
    time.sleep(1)   # NEMAZAT 
    #EDU_Slave_1.write(f':TRIGger{1}:SOURce EXTernal') 
    #EDU_Slave_1.write(f':TRIGger{2}:SOURce EXTernal') 
    

    state = False

    EDU_Master.write(':SOURce1:VOLTage:LIMit:HIGH %G' %  2.0)                   # Set limits for both channels
    EDU_Master.write(':SOURce1:VOLTage:LIMit:LOW %G' % -2.0)
    EDU_Master.write(':SOURce2:VOLTage:LIMit:HIGH %G' % 2.0)
    EDU_Master.write(':SOURce2:VOLTage:LIMit:LOW %G' %  -2.0)

    EDU_Master.write(':OUTPut%d:STATe %d' % (OUTPut_num_, state))
    EDU_Master.write(':OUTPut%d:STATe %d' % (OUTPut_num_2, state))

    #EDU_Slave_1.write(':OUTPut%d:STATe %d' % (OUTPut_num_, state))
    #EDU_Slave_1.write(':OUTPut%d:STATe %d' % (OUTPut_num_2, state))
    time.sleep(1)
    EDU_Master.write('*WAI')

    print("\033[95m🔬 Amplitude vectors aligned. Stimulation system standing by.\033[0m")
    start_check_list = list()
    
   


    step = [0,0]
    spinner = ['◜', '◝', '◞', '◟']
    numberOf100msTimeSteps = duration * 10
    CURRENTVOLTAGE = [0,0]
    Devs = [EDU_Master]

    EDU_Master.write(':SOURce%d:VOLTage %G' % (1, 0.01))
    EDU_Master.write(':SOURce%d:VOLTage %G' % (2, 0.01))
    EDU_Master.write(f"SOUR1:FREQ {conditions[0][0]}")
    EDU_Master.write(f"SOUR2:FREQ {conditions[0][1]}")
    EDU_Master.write('*WAI')
    check_of_input = input(f"You are about to start stimualtion with {len(conditions)}    [y/n]")
    start_check_list.append(check_of_input)
    
    Start = input("Launch STIMULATION [y/n]:    ")
    start_check_list.append(Start)

    if all(item == "y" for item in start_check_list):
        #EDU_Master.write('*TRG')
        start=time.time()
        counter = 0
        for con in conditions:
            EDU_Master.write(f"SOUR1:FREQ {con[0]}")
            EDU_Master.write(f"SOUR2:FREQ {con[1]}")
            endAmplitude = [con[2], con[2]]
            current_values = [float(EDU_Master.query('SOUR1:VOLT?')),float(EDU_Master.query('SOUR2:VOLT?'))]
            EDU_Master.write('*WAI')
            if any(x >= 0.1 for x in current_values):
                print("Cant ramp up from non zero amplitude as starting point!")
                for val in current_values:
                    print(f"Value:: {val}")
                break
            print("Ramping up start")
            state = True

            EDU_Master.write(':OUTPut%d:STATe %d' % (OUTPut_num_, state))
            EDU_Master.write(':OUTPut%d:STATe %d' % (OUTPut_num_2, state))
            EDU_Master.write('*WAI')
            
            time.sleep(0.5)

            EDU_Master.write(f':TRIGger{1}:SOURce BUS') 
            EDU_Master.write(f':TRIGger{2}:SOURce BUS')
            time.sleep(1)
            EDU_Master.write(':OUTPut%d:TRIGger:STATe %d' % (1, True))
            time.sleep(1)   # NEMAZAT 
            
            
            counter += 1
            print(f"starting with condition {counter} and folowing parameters: [freq1, freq2, amp]  {con}")
            now = datetime.datetime.now()
            print(f"t = {now.time()}")
            subsec = 0
            while subsec <= inter_cyc-1:
                print(f"subsection@{subsec} condition: @{counter}")
                subsec +=1
                EDU_Master.write('*TRG')

            
                ramp([EDU_Master],[endAmplitude[0],endAmplitude[1]],duration)
                print("\033[38;5;82mRAMP DONE ✔\033[0m")
                now = datetime.datetime.now()
                print(f"t = {now.time()}")
                
                
                time.sleep(Stim_dur)
                
                
                check_val = CURRENTVOLTAGE
                CURRENTVOLTAGE[0] = float(EDU_Master.query('SOUR1:VOLT?'))
                EDU_Master.write('*WAI')
                CURRENTVOLTAGE[1] = float(EDU_Master.query('SOUR2:VOLT?'))
                EDU_Master.write('*WAI')
                if np.allclose(CURRENTVOLTAGE, check_val):
                        print("ALL OK")
                else:
                        print("panic")
                        print(f"the rampued up: {check_val}")
                        print(f"Obtained: {CURRENTVOLTAGE}")
               
                now = datetime.datetime.now()
                print(f"t = {now.time()}")
                '''
                current_values = [float(EDU_Master.query('SOUR1:VOLT?')),float(EDU_Master.query('SOUR2:VOLT?'))]
                if any(x <= 0.003 for x in current_values):
                    print("Cant ramp down from zero amplitude as starting point!")
                    for val in current_values:
                        print(f"Value:: {val}")
                    continue
                '''
                print("Ramping down start")

            
           
                ramp([EDU_Master],[0,0],5)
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
            
            
    state = False
    EDU_Master.write('SYSTem:BEEPer:IMMediate')

    EDU_Master.write(':OUTPut%d:STATe %d' % (OUTPut_num_, state))
    EDU_Master.write(':OUTPut%d:STATe %d' % (OUTPut_num_2, state))

    #EDU_Slave_1.write(':OUTPut%d:STATe %d' % (OUTPut_num_, state))
    #EDU_Slave_1.write(':OUTPut%d:STATe %d' % (OUTPut_num_2, state))

    time.sleep(1)
    EDU_Master.close()
    #EDU_Slave_1.close()

    rm.close()



