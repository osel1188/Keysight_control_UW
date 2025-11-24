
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
    OUTPut_num_=1
    state=True
    OUTPut_num_2=2
    now = datetime.datetime.now()


# Start keyboard listener in a separate thread
    listener = threading.Thread(target=listen_keys, daemon=True)
    listener.start()
    rm = visa.ResourceManager()

    EDU_Master = rm.open_resource('USB0::0x2A8D::0x8D01::CN61310059::0::INSTR')
    EDU_Master.write('*WAI')
    EDU_Master.clear()


    EDU_Master.write('*WAI')


    time.sleep(1)
    print("KeySights Connected")

    EDU_Master.write(':SOURce1:APPLy:SINusoid 9000,0')
    EDU_Master.write(':SOURce2:APPLy:SINusoid 9130,0')
    EDU_Master.write('*WAI')

    # ---- MASTER - OUTPUT 1 ----
    EDU_Master.write(':OUTPut1:STATe OFF')
    EDU_Master.write(':OUTPut1:LOAD INFinity')
    # ---- MASTER - SOURCE 1 ----
    EDU_Master.write(':SOURce1:FUNCtion SIN')
#     EDU_Master.write(':SOURce1:BURSt:NCYCles INFinity')
#     EDU_Master.write(':SOURce1:BURSt:STATe 1')
#     EDU_Master.write(':SOURce1:BURSt:MODE TRIGgered')        # enable Triggered burst mode
#     EDU_Master.write(':SOURce1:BURSt:PHASe 0')
    # ---- MASTER - OUTPUT 2 ----
    EDU_Master.write(':OUTPut2:STATe OFF')
    EDU_Master.write(':OUTPut2:LOAD INFinity')
    # ---- MASTER - SOURCE 2 ----
    EDU_Master.write(':SOURce2:FUNCtion SIN')
#     EDU_Master.write(':SOURce2:BURSt:NCYCles INFinity')
#     EDU_Master.write(':SOURce2:BURSt:STATe 1')
#     EDU_Master.write(':SOURce2:BURSt:MODE TRIGgered')        # Triggered burst mode
#     EDU_Master.write(':SOURce2:BURSt:PHASe 0')



#     EDU_Master.write(':TRIGger1:SOURce BUS')
#     EDU_Master.write(':TRIGger1:SOURce BUS')
#     EDU_Master.write(':OUTPut1:TRIGger:STATe 1')
    time.sleep(1)   # NEMAZAT

    # Make sure outputs are initially off
    EDU_Master.write(':OUTPut1:STATe OFF')
    EDU_Master.write(':OUTPut2:STATe OFF')

    time.sleep(1)

    EDU_Master.write('*WAI')

    time.sleep(0.5)

    print("\033[95m🔬 Amplitude vectors aligned. Stimulation system standing by.\033[0m")

    EDU_Master.write(':SOURce1:VOLTage %G' % 0.1)
    EDU_Master.write(':SOURce2:VOLTage %G' % 0.1)
  

    current_values = [float(EDU_Master.query('SOUR1:VOLT?')),
                      float(EDU_Master.query('SOUR2:VOLT?'))]


    EDU_Master.write(':OUTPut1:STATe ON')
    EDU_Master.write(':OUTPut2:STATe ON')
    EDU_Master.write(':SOURce1:VOLTage:LIMit:HIGH %G' %  2.0)
    EDU_Master.write(':SOURce1:VOLTage:LIMit:LOW %G' % -2.0)
    EDU_Master.write(':SOURce2:VOLTage:LIMit:HIGH %G' % 2.0)
    EDU_Master.write(':SOURce2:VOLTage:LIMit:LOW %G' %  -2.0)
    EDU_Master.write(':SOURce1:VOLTage:LIMit:STATE %G' % 1)
    EDU_Master.write(':SOURce2:VOLTage:LIMit:STATE %G' % 1)


    EDU_Master.write('*WAI')

    time.sleep(0.5)


    duration = 5  # seconds
    # conditions in form of [[freq1, freq2,amp],[]]
    conditions = [[4000,2],[4000,4]]


    step = [0,0]
    spinner = ['◜', '◝', '◞', '◟']
    numberOf100msTimeSteps = duration * 10
    CURRENTVOLTAGE = [0,0]
    Devs = [EDU_Master]
    

    EDU_Master.write('*TRG')
    start=time.time()
    counter = 0
    for con in conditions:
        endAmplitude = [con[1], con[1]]

        for i in range(0,len(step)):
                step[i] = (endAmplitude[i]-CURRENTVOLTAGE[i])/numberOf100msTimeSteps
        EDU_Master.write(f':SOURce1:APPLy:SINusoid {con[0]},0')
        
        EDU_Master.write(':OUTPut2:STATe OFF')

        counter += 1
        print(f"starting with condition {counter} and folowing parameters: [freq1, freq2, amp]  {con}")
        now = datetime.datetime.now()
        print(f"t = {now.time()}")
        subsec = 0
        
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
                        
                time.sleep(0.1)
        print("\033[38;5;82mRAMP DONE ✔\033[0m")
        now = datetime.datetime.now()
        print(f"t = {now.time()}")

        time.sleep(55)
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
                        
                time.sleep(0.1)
        print("One cycle down _ 1 minute NO-STIM")
        now = datetime.datetime.now()
        print(f"t = {now.time()}")
        time.sleep(55)
        now = datetime.datetime.now()
        print(f"t = {now.time()}")

    conditions = [[4000,2],[4000,4]]


    step = [0,0]
    spinner = ['◜', '◝', '◞', '◟']
    numberOf100msTimeSteps = duration * 10
    CURRENTVOLTAGE = [0,0]
    Devs = [EDU_Master]
    

    EDU_Master.write('*TRG')
    start=time.time()
    counter = 0
    EDU_Master.write(':OUTPut2:STATe ON')

    for con in conditions:
        endAmplitude = [con[1], con[1]]

        for i in range(0,len(step)):
                step[i] = (endAmplitude[i]-CURRENTVOLTAGE[i])/numberOf100msTimeSteps
        EDU_Master.write(f':SOURce2:APPLy:SINusoid {con[0]},0')
        EDU_Master.write(':OUTPut1:STATe OFF')

        counter += 1
        print(f"starting with condition {counter} and folowing parameters: [freq1, freq2, amp]  {con}")
        now = datetime.datetime.now()
        print(f"t = {now.time()}")
        subsec = 0
        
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

                        
                        if j == 1:
                                Devs[0].write(':SOURce2:VOLTage %G' % CURRENTVOLTAGE[j])

                time.sleep(0.1)
        print("\033[38;5;82mRAMP DONE ✔\033[0m")
        now = datetime.datetime.now()
        print(f"t = {now.time()}")

        time.sleep(55)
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

                        
                        if j == 1:
                                Devs[0].write(':SOURce2:VOLTage %G' % CURRENTVOLTAGE[j])
                        
                time.sleep(0.1)
        print("One cycle down _ 1 minute NO-STIM")
        now = datetime.datetime.now()
        print(f"t = {now.time()}")
        time.sleep(55)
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
