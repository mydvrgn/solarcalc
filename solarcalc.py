## Solar Calculator
# Import Modules
import pandas as pd

# Choose Panel from dataset
PANEL_VOC = float(input("Input Panel Open Circuit Voltage: "))
PANEL_ISC = float(input("Input Panel Short Circuit Current: "))
PANEL_VMPP = float(input("Input Panel MPPT Voltage: "))
PANEL_IMPP = float(input("Input Panel MPPT Current: "))
PANEL_ALPHAVOC = float(input("Input Panel Temperature Coefficient of Voc: "))/100
PANEL_ALPHAVMPP = float(input("Input Panel Temperature Coefficient of Vmpp: "))/100
PANEL_ALPHAISC = float(input("Input Panel Temperature Coefficient of Isc: "))/100
PANEL_ALPHAIMPP = float(input("Input Panel Temperature Coefficient of Impp: "))/100
PANEL_POWER = float(input("Input Panel Max Power in Wp"))
STC = 25 # standard panel testing
# G98 or G99

# Inverter Information
INVERTER_MPPT = int(input("Enter the number of MPPT your inverter has: "))
INVERTER_MAXIMUM_DC_VOLTAGE = float(input("Enter the Maximum DC Input Voltage: "))
INVERTER_MINIMUM_DC_VOLTAGE = float(input("Enter the Minimum DC Input Voltage: "))
INVERTER_MPPT_MAXIMUM_VOLTAGE = float(input("Enter the Maximum MPPT Input Voltage: "))
INVERTER_MPPT_MINIMUM_VOLTAGE = float(input("Enter the Minimum MPPT Input Voltage: "))
INVERTER_MAXIMUM_DC_INPUT_CURRENT = float(input("Enter the Maximum MPPT Input Current: "))

# Site Conditions
TEMP_MINIMUM = float(input("Enter minimum ambient temperature at the site: "))
TEMP_MAXIMUM = float(input("Enter maximum ambient temperature at the site: "))

TOTAL_PANELS = float(input("Enter number of panels to assign:"))
# Calculation function
def calculate_Vmpp(string_number, temperature): 
    Vmpp = string_number * PANEL_VMPP + (string_number * PANEL_VMPP * (STC - temperature) * PANEL_ALPHAVMPP)
    return Vmpp

def calculate_Voc(string_number, temperature):
    Voc = string_number * PANEL_VOC + (string_number * PANEL_VOC * (STC - temperature) * PANEL_ALPHAVOC)
    return Voc

def calculate_Isc(parallel_number, temperature):
    Isc = parallel_number * PANEL_ISC + (parallel_number * PANEL_ISC * (STC - temperature) * PANEL_ALPHAISC)
    return Isc

def calculate_Impp(parallel_number, temperature):
    Impp = parallel_number * PANEL_IMPP + (parallel_number * PANEL_IMPP * (STC - temperature) * PANEL_ALPHAIMPP)
    return Impp

#functions to replace string when initial settings does not meet the standards
def replace_string(mppt_number):
    string_number = float(input(f"Enter the number of panel per string for MPPT {mppt_number}: "))
    Voc_min15 = calculate_Voc(string_number=string_number, temperature=-15) # according to x standard
    Voc_40 = calculate_Voc(string_number=string_number, temperature=40)
    Vmpp_min15 = calculate_Vmpp(string_number=string_number, temperature=-15) # according to x standard
    Vmpp_40 = calculate_Vmpp(string_number=string_number, temperature=40) # according to x standard
    return string_number, Voc_min15, Voc_40, Vmpp_min15, Vmpp_40

def replace_parallel(mppt_number):
    parallel_number = float(input(f"Enter the number of string in parallel for MPPT {mppt_number}: "))
    Impp_min15 = calculate_Isc(parallel_number=parallel_number, temperature=-15)
    Impp_40 = calculate_Isc(parallel_number=parallel_number, temperature=40)
    return parallel_number, Impp_min15, Impp_40

# Main Calculator
def assign_strings():
    MPPT_data = {}
    total_panels = 0
    for i in range(INVERTER_MPPT):
        string_number = float(input(f"Enter the number of panel per string for MPPT {i+1}: "))
        # Voc Calculation
        Voc_min15 = calculate_Voc(string_number=string_number, temperature=-15) # according to x standard
        Voc_40 = calculate_Voc(string_number=string_number, temperature=40) # according to x standard
        # Check Voc values against Inverter Voltages
        if Voc_min15 > INVERTER_MAXIMUM_DC_VOLTAGE:
            print("Warning. Panel Open Circuit Voltage at -15 C exceeds Inverter maximum DC Input Voltage. Please reduce panels to the string. ")
            string_number, Voc_min15, Voc_40, Vmpp_min15, Vmpp_40 = replace_string(mppt_number=i+1)
        else:
            pass
        if Voc_40 < INVERTER_MPPT_MINIMUM_VOLTAGE:
            print("Warning. Panel Open Circuit Voltage at 40 C is less than Inverter MPPT Minimum Voltage. This will cause the inverter to not take in PV output. Please add more panels to the string.")
            string_number, Voc_min15, Voc_40, Vmpp_min15, Vmpp_40 = replace_string(mppt_number=i+1)
        else:
            pass
        # Vmpp Calculation
        Vmpp_min15 = calculate_Vmpp(string_number=string_number, temperature=-15) # according to x standard
        Vmpp_40 = calculate_Vmpp(string_number=string_number, temperature=40) # according to x standard

        # Check Vmpp values against Inverter Voltages
        if Vmpp_min15 > INVERTER_MPPT_MAXIMUM_VOLTAGE:
            print("Warning. Vmpp at -15C exceeds Inverter maximum MPPT Input Voltage. Please reduce the numbers of panels on the string. ")
            string_number, Voc_min15, Voc_40, Vmpp_min15, Vmpp_40 = replace_string(mppt_number=i+1)
        else:
            pass
        if Vmpp_40 < INVERTER_MPPT_MINIMUM_VOLTAGE:
            print("Warning. Vmpp at 40C does not reach the Inverter MPPT Minimum Voltage. Please add more panels to the string.")
            string_number, Voc_min15, Voc_40, Vmpp_min15, Vmpp_40 = replace_string(mppt_number=i+1)

        #Input parallel number
        parallel_number = float(input(f"Enter the number of string in parallel for MPPT {i+1}: "))

        # Calculate Impp
        Impp_40 = calculate_Impp(parallel_number=parallel_number, temperature=40)

        #Check Impp to not exceed maximum MPPT Input Current
        if Impp_40 > INVERTER_MAXIMUM_DC_INPUT_CURRENT:
            print("Warning. Panel MPPT Input Current exceeds Inverter Maximum MPPT Input Current. Please reduce the number of parallels. ")
            parallel_number, Impp_min15, Impp_40 =  replace_parallel(mppt_number=i+1)
        else:
            pass
        Isc_40 = calculate_Isc(parallel_number=parallel_number, temperature=40)
        # recommendation rating
        fuse_rating = Isc_40 * 1.25
        MPPT_data[f"MPPT{i+1}"] = string_number, parallel_number
        total_panels += string_number * parallel_number
        print(f"MPPT {i+1} contains {string_number} in string and {parallel_number} in parallel. \n Assigned panels = {string_number * parallel_number} panels. \n Total power per MPPT is {string_number * parallel_number * PANEL_POWER}. You have {TOTAL_PANELS - total_panels} panels left to assign.")
    Array = pd.DataFrame.from_dict(array_string, orient="index", columns=["String", "Parallel"])
    print(Array)
    
assign_strings()