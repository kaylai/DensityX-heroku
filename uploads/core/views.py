from django.shortcuts import render
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.http import HttpResponse

from uploads.core.models import Document

from math import *
import pandas as pd
from io import BytesIO

import constants as cnst

##************VERSION**************##
#VERSION 2.0.0
#UPDATED JUNE 2026
#MIT LICENSED

def readthedocs(request): #this allows the code to render the readthedocs.html file
    return render(request, 'core/readthedocs.html')

def home(request):
    documents = Document.objects.all()
    return render(request, 'core/home.html', { 'documents': documents })


def simple_upload(request):
    if request.method == 'POST' and request.FILES['myfile']:
        myfile = request.FILES['myfile']
        fs = FileSystemStorage()
        filename = fs.save(myfile.name, myfile)
        uploaded_file_url = fs.url(filename)

        #call to python script
        xlsx = process_file(myfile.name)
        return xlsx
    return render(request, 'core/home.html')

def calculate_partial_molar_volumes(data:pd.Series) -> pd.Series:
    """Calculate the partial molar volumes for all components ofa single melt
    composition at given P and T.
    
    Parameters
    ----------
    data: pd.Series()
        Series containing melt composition in mole fraction oxides, temperature in
        Kelvin as "T_K", and pressure in bars as "P".
    
    Returns
    -------
    pd.Series()
    """
    # calculate numerator
    numer = {ox: data[ox] * cnst.molecular_weights[ox] for ox in cnst.oxides}
    
    # calcualte denominator
    denom = {
            ox: (
                cnst.partial_molar_volumes[ox] + 
                (cnst.dVdT[ox] * (data["T_K"] - cnst.T_ref[ox])) +
                (cnst.dVdP[ox] * (data["P"] - 1))
            ) for ox in cnst.oxides
        }
    
    component_density = {ox: numer[ox]/denom[ox] for ox in cnst.oxides}
    
    
    #calculating the component density in two equations: one for the denominator, one for the numerator. 
    #A new numerator is calculated for each oxide.
    for index, row in data.iterrows():
        numer= {ox: row[ox] * cnst.molecular_weights[ox] for ox in cnst.oxides}
        denom = {
            ox: (
                cnst.partial_molar_volumes[ox] + 
                (cnst.dVdT[ox] * (row["T_K"] - cnst.T_ref[ox])) +
                (cnst.dVdP[ox] * (row["P"] - 1))
            )
        }
        component_density = {ox: numer[ox]/denom[ox] for ox in cnst.oxides}
        V_liq = {ox:
            (
                cnst.partial_molar_volumes[ox] + 
                (cnst.dVdT[ox] * (row["T_K"]-cnst.T_ref[ox])) +
                (cnst.dVdP[ox] * row['P'])
            ) *
            row[ox]
             }


def process_file(file_handle):
    data = pd.read_excel('media/' + file_handle) #import excel file chosen by user

    data = data.fillna(value=0) #Replace any empty cells (which read in as NaN) with 0
    original_user_data = data.copy()

    data["OriginalSum"] = [sum(data[ox]) for ox in cnst.oxides]
    data["T_K"]         = data["T"]         + 273
    
    # Normalize original wt% values
    data_norm = data.copy()
    for ox in cnst.oxides:
        data_norm.loc[:,ox] /= data['OriginalSum']
        data_norm.loc[:,ox] *= 100
    
    # Convert wt% oxides to mol fraction
    data_mol_fraction = data_norm.copy()
    for ox in cnst.oxides:
        data_mol_fraction.loc[:,ox] /= cnst.molecular_weights[ox]
    data_mol_fraction['MolPropOxSum'] = [sum(data[ox]) for ox in cnst.oxides]
    for ox in cnst.oxides:
        data_mol_fraction.loc[:,ox] /= data_mol_fraction['MolPropOxSum']

    #calculating the component density in two equations: one for the denominator, one for the numerator. 
    #A new numerator is calculated for each oxide.
    for index, row in data.iterrows():
        numer= {ox: row[ox] * cnst.molecular_weights[ox] for ox in cnst.oxides}
        denom = {
            ox: (
                cnst.partial_molar_volumes[ox] + 
                (cnst.dVdT[ox] * (row["T_K"] - cnst.T_ref[ox])) +
                (cnst.dVdP[ox] * (row["P"] - 1))
            )
        }
        component_density = {ox: numer[ox]/denom[ox] for ox in cnst.oxides}
        V_liq = {ox:
            (
                cnst.partial_molar_volumes[ox] + 
                (cnst.dVdT[ox] * (row["T_K"]-cnst.T_ref[ox])) +
                (cnst.dVdP[ox] * row['P'])
            ) *
            row[ox]
             }

    #Calculate the individual Vliq for each oxide
    data["IndivVliq_SiO2"]  = (MV_SiO2  + (dVdT_SiO2    * (data["T_K"] - Tref_SiO2))  + (dVdP_SiO2      * (data["P"]-1))) * data["SiO2"]
    data["IndivVliq_TiO2"]  = (MV_TiO2  + (dVdT_TiO2    * (data["T_K"] - Tref_TiO2))  + (dVdP_TiO2      * (data["P"]-1))) * data["TiO2"]
    data["IndivVliq_Al2O3"] = (MV_Al2O3 + (dVdT_Al2O3   * (data["T_K"] - Tref_Al2O3)) + (dVdP_Al2O3     * (data["P"]-1))) * data["Al2O3"]
    data["IndivVliq_Fe2O3"] = (MV_Fe2O3 + (dVdT_Fe2O3   * (data["T_K"] - Tref_Fe2O3)) + (dVdP_Fe2O3     * (data["P"]-1))) * data["Fe2O3"]
    data["IndivVliq_FeO"]   = (MV_FeO   + (dVdT_FeO     * (data["T_K"] - Tref_FeO))   + (dVdP_FeO       * (data["P"]-1))) * data["FeO"]
    data["IndivVliq_MgO"]   = (MV_MgO   + (dVdT_MgO     * (data["T_K"] - Tref_MgO))   + (dVdP_MgO       * (data["P"]-1))) * data["MgO"]
    data["IndivVliq_CaO"]   = (MV_CaO   + (dVdT_CaO     * (data["T_K"] - Tref_CaO))   + (dVdP_CaO       * (data["P"]-1))) * data["CaO"]
    data["IndivVliq_Na2O"]  = (MV_Na2O  + (dVdT_Na2O    * (data["T_K"] - Tref_Na2O))  + (dVdP_Na2O      * (data["P"]-1))) * data["Na2O"]
    data["IndivVliq_K2O"]   = (MV_K2O   + (dVdT_K2O     * (data["T_K"] - Tref_K2O))   + (dVdP_K2O       * (data["P"]-1))) * data["K2O"]
    data["IndivVliq_H2O"]   = (MV_H2O   + (dVdT_H2O     * (data["T_K"] - Tref_H2O))   + (dVdP_H2O       * (data["P"]-1))) * data["H2O"]

    #Calculate the sum of all Vliq oxides for each sample
    data["VliqSum"] = data["IndivVliq_SiO2"] + data["IndivVliq_TiO2"] + data["IndivVliq_Al2O3"] + data["IndivVliq_Fe2O3"] + data["IndivVliq_FeO"] + data["IndivVliq_MgO"] + data["IndivVliq_CaO"] + data["IndivVliq_Na2O"] + data["IndivVliq_K2O"] + data["IndivVliq_H2O"]


    #Calculate Indiv X*MW
    data.loc[:,'SiO2']  *= MW_SiO2
    data.loc[:,'TiO2']  *= MW_TiO2
    data.loc[:,'Al2O3'] *= MW_Al2O3
    data.loc[:,'Fe2O3'] *= MW_Fe2O3
    data.loc[:,'FeO']   *= MW_FeO
    data.loc[:,'MgO']   *= MW_MgO
    data.loc[:,'CaO']   *= MW_CaO
    data.loc[:,'Na2O']  *= MW_Na2O
    data.loc[:,'K2O']   *= MW_K2O
    data.loc[:,'H2O']   *= MW_H2O
    #From this point, oxide column values are in X*MW

    #Calculate the sume of X*MW oxides
    data["XMW_Sum"]     = data["SiO2"] + data["TiO2"] + data["Al2O3"] + data["Fe2O3"] + data["FeO"] + data["MgO"] + data["CaO"] + data["Na2O"] + data["K2O"] + data["H2O"]


    #Calculate the density of the melt in g/cm3 and in g/L
    data["Density_g_per_cm3"]   = data["XMW_Sum"] / data["VliqSum"]
    data["Density_g_per_L"]     = data["Density_g_per_cm3"] * 1000

    #Translate oxide column values back into wt% for the output spreadsheet
    data.loc[:,'SiO2']  = norm_WP_SiO2
    data.loc[:,'TiO2']  = norm_WP_TiO2
    data.loc[:,'Al2O3'] = norm_WP_Al2O3
    data.loc[:,'Fe2O3'] = norm_WP_Fe2O3
    data.loc[:,'FeO']   = norm_WP_FeO
    data.loc[:,'MgO']   = norm_WP_MgO
    data.loc[:,'CaO']   = norm_WP_CaO
    data.loc[:,'Na2O']  = norm_WP_Na2O
    data.loc[:,'K2O']   = norm_WP_K2O
    data.loc[:,'H2O']   = norm_WP_H2O

    #Uncertainty Calculations
    #Partial Molar Volume,
    error_MV = {ox: cnst.error_fraction(
        cnst.partial_molar_volumes[ox],
        cnst.partial_molar_volume_uncertainties[ox],
        ) for ox in cnst.oxides}

    #dVdT values
    error_dVdT = {ox: cnst.error_fraction(
        cnst.dVdT[ox],
        cnst.dVdT_uncertainties[ox],
        ) for ox in cnst.oxides}

    #dVdP values
    error_dVdP = {ox: cnst.error_fraction(
        cnst.dVdP[ox],
        cnst.dVdP_uncertainties[ox],
        ) for ox in cnst.oxides}

    #calculate square values
    percent_error_Vliq = {}
    for key in error_MV:
        percent_error_Vliq[key] = sqrt(error_MV[key]**2 + error_dVdT[key]**2 + error_dVdP[key]**2)

    data["Unc_Vliq_SiO2"]  = data["IndivVliq_SiO2"]     * percent_error_Vliq['SiO2']
    data["Unc_Vliq_TiO2"]  = data["IndivVliq_TiO2"]     * percent_error_Vliq['TiO2']
    data["Unc_Vliq_Al2O3"] = data["IndivVliq_Al2O3"]    * percent_error_Vliq['Al2O3']
    data["Unc_Vliq_Fe2O3"] = data["IndivVliq_Fe2O3"]    * percent_error_Vliq['Fe2O3']
    data["Unc_Vliq_FeO"]   = data["IndivVliq_FeO"]      * percent_error_Vliq['FeO']
    data["Unc_Vliq_MgO"]   = data["IndivVliq_MgO"]      * percent_error_Vliq['MgO']
    data["Unc_Vliq_CaO"]   = data["IndivVliq_CaO"]      * percent_error_Vliq['CaO']
    data["Unc_Vliq_Na2O"]  = data["IndivVliq_Na2O"]     * percent_error_Vliq['Na2O']
    data["Unc_Vliq_K2O"]   = data["IndivVliq_K2O"]      * percent_error_Vliq['K2O']
    data["Unc_Vliq_H2O"]   = data["IndivVliq_H2O"]      * percent_error_Vliq['H2O']

    data["unc_VliqSum"] = (  data["Unc_Vliq_SiO2"] +
                        data["Unc_Vliq_TiO2"] +
                        data["Unc_Vliq_Al2O3"]+
                        data["Unc_Vliq_Fe2O3"]+
                        data["Unc_Vliq_FeO"]  +
                        data["Unc_Vliq_MgO"]  +
                        data["Unc_Vliq_CaO"]  +
                        data["Unc_Vliq_Na2O"] +
                        data["Unc_Vliq_K2O"]  +
                        data["Unc_Vliq_H2O"]  )


    #calculate error on density value
    data['Uncertainty_g_per_cm3'] = data["unc_VliqSum"] / data["VliqSum"]
    data['Uncertainty_g_per_L'] = data["Uncertainty_g_per_cm3"] * 1000

    #Make a sheet with only the important output data
    index = data["Sample_ID"]
    columns = [data["Sample_ID"], data["SiO2_(Normalized)"], data["H2O_(Normalized)"], data["T"], data["P"], data["Density_g_per_cm3"], data["Uncertainty_g_per_cm3"], data["Density_g_per_L"], data["Uncertainty_g_per_L"]]
    output = pd.DataFrame(index, columns)

    #Make a sheet with original user input data
    index = data["Sample_ID"]
    columns = [data["Sample_ID"], data["SiO2 (User Input)"], orig_WP_TiO2, orig_WP_Al2O3, orig_WP_Fe2O3, orig_WP_FeO, orig_WP_MgO, orig_WP_CaO, orig_WP_Na2O, orig_WP_K2O, orig_WP_H2O, data["OriginalSum"], data["T"], data["P"]]
    original_user_data = pd.DataFrame(index, columns)

    #Make a sheet with normalized user data
    index = data["Sample_ID"]
    columns = [data["Sample_ID"], data["SiO2_(Normalized)"], norm_WP_TiO2, norm_WP_Al2O3, 
               norm_WP_Fe2O3, norm_WP_FeO, norm_WP_MgO, norm_WP_CaO, norm_WP_Na2O, norm_WP_K2O, 
               norm_WP_H2O, data["T"], data["P"]]
    normed_user_data = pd.DataFrame(index, columns)

    excel_file = BytesIO()

    xlwriter = pd.ExcelWriter(excel_file, engine='xlsxwriter')

    output.to_excel(xlwriter, sheet_name='Density Data')
    original_user_data.to_excel(xlwriter, sheet_name='User Input')
    normed_user_data.to_excel(xlwriter, sheet_name='Normalized Data')
    #NOTE there is an option in the downloadable DensityX.py file (github) to switch on debugging, which writes all calculated values to excel file. This is not implemented in the online (Heroku) version.
    xlwriter.close()

    excel_file.seek(0)

    response = HttpResponse(excel_file.read(), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response['Content-Disposition'] = 'attachment; filename=DensityX-result.xlsx'

    return response
