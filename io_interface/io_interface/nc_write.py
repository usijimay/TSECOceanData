import os
import numpy as np
import netCDF4
import subprocess

def write_1d(output_file, x, var, varname, tname = 'time', taxis = 'T', tbgn_name = '0001-01', standard_name = '', var_unit = '', long_name = '', ERR = -9.99e33, nc_format = 'NETCDF4', compress = False):

    nc_out = netCDF4.Dataset(output_file, 'w', format= nc_format)
    if tname == 'time':
        nc_out.createDimension(tname, None)
        x_out = nc_out.createVariable(tname, np.dtype('double').char, (tname, ))
        # time_out.long_name = tname
        x_out.units = 'days since ' + (tbgn_name) + '-01 00:00:00'
        x_out.axis = 'T'
    else:
        x_out = nc_out.createVariable(tname, np.dtype('double').char, (tname))
        nc_out.createDimension(tname, np.shape(var)[0])                
        # x_out.xg_name = tname
        # x_out.units = xunit
        x_out.axis = taxis


    var_out = nc_out.createVariable(varname, np.dtype('float32').char, (tname), fill_value = ERR)
        
    if (standard_name == '')*(var_unit == '') :
        standard_name, var_unit = variable_names(varname)
                
    var_out.standard_name = standard_name    
    var_out.units = var_unit

    if long_name == '':
        var_out.long_name = standard_name
    else:
        var_out.long_name = long_name       


    x_out[:] = x
    var_out[:] = var.astype('float32')

    nc_out.close()
    if compress:
        cmpdir = os.path.dirname(__file__)
        subprocess.run(cmpdir+'/nccomp.sh ' + output_file, shell = True)


def write_woa1x1_3d(output_file, time, lon, lat, var, varname, tbgn_name = '0001-01', standard_name = '', var_unit = '', ERR = -9.99e33, nc_format = 'NETCDF4', compress = False, tname = 'time', xname = 'lon', yname = 'lat'):

    nc_out = netCDF4.Dataset(output_file, 'w', format= nc_format)
    nc_out.createDimension(xname, np.shape(var)[2])                
    nc_out.createDimension(yname, np.shape(var)[1])     
    nc_out.createDimension(tname, None) 
    
    lon_out = nc_out.createVariable(xname, np.dtype('double').char, (xname))
    # lon_out.long_name = 'longitude'
    # lon_out.units = 'degrees_east'
    lon_out.axis = 'X'
    
    lat_out = nc_out.createVariable(yname, np.dtype('double').char, (yname))
    # lat_out.long_name = 'latitude'
    # lat_out.units = 'degrees_north'
    lat_out.axis = 'Y'
    
    
    time_out = nc_out.createVariable(tname, np.dtype('double').char, (tname, ))
    # time_out.long_name = tname
    time_out.units = 'days since ' + (tbgn_name) + '-01 00:00:00'
    time_out.axis = 'T'
    # time_out.calendar = 'proleptic_gregorian'
    
    # var_out = nc_out.createVariable(varname, np.dtype('float32').char, (tname, yname, xname), fill_value = np.array(ERR, dtype = 'float32'))

    var_out = nc_out.createVariable(varname, np.dtype('float32').char, (tname, yname, xname), fill_value = ERR)

    if (standard_name == '')*(var_unit == '') :
        standard_name, var_unit = variable_names(varname)
        
    var_out.long_name = standard_name
    var_out.units = var_unit


    lon_out[:] = lon
    lat_out[:] = lat
    time_out[:] = time
    var_out[:,:,:] = var.astype('float32')

    nc_out.close()

    if compress:
        cmpdir = os.path.dirname(__file__)
        subprocess.run(cmpdir+'/nccomp.sh ' + ofbase+str(year)+'.nc', shell = True)

    

def write_woa1x1_4d(output_file, time, depth, lon, lat, var, varname, tbgn_name = '0001-01', standard_name = '', var_unit = '', ERR = -9.99e33, nc_format = 'NETCDF4', compress = False, tname = 'time', xname = 'lon', yname = 'lat', zname = 'depth'):

    nc_out = netCDF4.Dataset(output_file, 'w', format= nc_format)
    nc_out.createDimension(xname, np.shape(var)[3])                
    nc_out.createDimension(yname, np.shape(var)[2])     
    nc_out.createDimension(zname, np.shape(var)[1])     
    nc_out.createDimension(tname, None) 
    
    lon_out = nc_out.createVariable(xname, np.dtype('double').char, (xname))
    # lon_out.long_name = 'longitude'
    # lon_out.units = 'degrees_east'
    lon_out.axis = 'X'
    
    lat_out = nc_out.createVariable(yname, np.dtype('double').char, (yname))
    # lat_out.long_name = 'latitude'
    # lat_out.units = 'degrees_north'
    lat_out.axis = 'Y'
    
    depth_out = nc_out.createVariable(zname, np.dtype('double').char, (zname))
    # depth_out.long_name = zname
    # depth_out.units = 'm'
    depth_out.axis = 'Z'
    
    time_out = nc_out.createVariable(tname, np.dtype('double').char, (tname, ))
    # time_out.long_name = tname
    time_out.units = 'days since ' + (tbgn_name) + '-01 00:00:00'
    time_out.axis = 'T'
    # time_out.calendar = 'proleptic_gregorian'
    
    # var_out = nc_out.createVariable(varname, np.dtype('float32').char, (tname, zname, yname, xname), fill_value = np.array(ERR, dtype = 'float32'))

    var_out = nc_out.createVariable(varname, np.dtype('float32').char, (tname, zname, yname, xname), fill_value = ERR)

    if (standard_name == '')*(var_unit == '') :
        standard_name, var_unit = variable_names(varname)
        
    var_out.long_name = standard_name
    var_out.units = var_unit


    lon_out[:] = lon
    lat_out[:] = lat
    depth_out[:] = depth
    time_out[:] = time
    var_out[:,:,:,:] = var.astype('float32')
    nc_out.close()

    if compress:
        cmpdir = os.path.dirname(__file__)
        subprocess.run(cmpdir+'/nccomp.sh ' + output_file, shell = True)
    



def write_woa1x1_3d_MVS(output_file, time, lon, lat, vrbs, varnames, tbgn_name = '0001-01', standard_names = [], var_units = [], ERR = -9.99e33, nc_format = 'NETCDF4', compress = False, tname = 'time', xname = 'lon', yname = 'lat'):

    nc_out = netCDF4.Dataset(output_file, 'w', format= nc_format)
    nc_out.createDimension(xname, np.size(lon))                
    nc_out.createDimension(yname, np.size(lat))     
    nc_out.createDimension(tname, None) 
    
    lon_out = nc_out.createVariable(xname, np.dtype('double').char, (xname))
    # lon_out.long_name = 'longitude'
    # lon_out.units = 'degrees_east'
    lon_out.axis = 'X'
    lon_out[:] = lon
    
    lat_out = nc_out.createVariable(yname, np.dtype('double').char, (yname))
    # lat_out.long_name = 'latitude'
    # lat_out.units = 'degrees_north'
    lat_out.axis = 'Y'
    lat_out[:] = lat
     
    time_out = nc_out.createVariable(tname, np.dtype('double').char, (tname, ))
    # time_out.long_name = tname
    time_out.units = 'days since ' + (tbgn_name) + '-01 00:00:00'
    time_out.axis = 'T'
    # time_out.calendar = 'proleptic_gregorian'
    time_out[:] = time
    

    for n in range(np.size(varnames)):
        varname = varnames[n]
        var = vrbs[n]


        # var_out = nc_out.createVariable(varname, np.dtype('float32').char, (tname, zname, yname, xname), fill_value = ERR)
        var_out = nc_out.createVariable(varname, np.dtype('float32').char, (tname, yname, xname), fill_value = ERR)
    
        # if (standard_name == '')*(var_unit == '') :
        if (np.size(standard_names)==0) or (np.size(var_units)==0):
            standard_name, var_unit = variable_names(varname)
            if np.size(standard_names)!=0:
                standard_name = standard_names[n]
            if np.size(var_units)!=0:
                var_unit = var_units[n]
        else:
            standard_name, var_unit = variable_names(varname)            
        

        
        var_out.long_name = standard_name
        var_out.units = var_unit
        var_out[:,:,:] = var.astype('float32')        

    nc_out.close()

    if compress:
        cmpdir = os.path.dirname(__file__)
        subprocess.run(cmpdir+'/nccomp.sh ' + output_file, shell = True)
    
def write_woa1x1_4d_MVS(output_file, time, depth, lon, lat, vrbs, varnames, tbgn_name = '0001-01', standard_names = [], var_units = [], ERR = -9.99e33, nc_format = 'NETCDF4', compress = False, tname = 'time', xname = 'lon', yname = 'lat', zname = 'depth'):

    nc_out = netCDF4.Dataset(output_file, 'w', format= nc_format)
    nc_out.createDimension(xname, np.size(lon))                
    nc_out.createDimension(yname, np.size(lat))     
    nc_out.createDimension(zname, np.size(depth))     
    nc_out.createDimension(tname, None) 
    
    lon_out = nc_out.createVariable(xname, np.dtype('double').char, (xname))
    # lon_out.long_name = 'longitude'
    # lon_out.units = 'degrees_east'
    lon_out.axis = 'X'
    lon_out[:] = lon
    
    lat_out = nc_out.createVariable(yname, np.dtype('double').char, (yname))
    # lat_out.long_name = 'latitude'
    # lat_out.units = 'degrees_north'
    lat_out.axis = 'Y'
    lat_out[:] = lat
    
    depth_out = nc_out.createVariable(zname, np.dtype('double').char, (zname))
    # depth_out.long_name = zname
    # depth_out.units = 'm'
    depth_out.axis = 'Z'
    depth_out[:] = depth    
    time_out = nc_out.createVariable(tname, np.dtype('double').char, (tname, ))
    # time_out.long_name = tname
    time_out.units = 'days since ' + (tbgn_name) + '-01 00:00:00'
    time_out.axis = 'T'
    # time_out.calendar = 'proleptic_gregorian'
    time_out[:] = time
    

    for n in range(np.size(varnames)):
        varname = varnames[n]
        var = vrbs[n]

        # var_out = nc_out.createVariable(varname, np.dtype('float32').char, (tname, zname, yname, xname), fill_value = np.array(ERR, dtype = 'float32'))

        var_out = nc_out.createVariable(varname, np.dtype('float32').char, (tname, zname, yname, xname), fill_value = ERR)

        if (np.size(standard_names)==0) or (np.size(var_units)==0):
            standard_name, var_unit = variable_names(varname)
            if np.size(standard_names)!=0:
                standard_name = standard_names[n]
            if np.size(var_units)!=0:
                var_unit = var_units[n]
        else:
            standard_name, var_unit = variable_names(varname)            

        var_out.long_name = standard_name
        var_out.units = var_unit
        var_out[:,:,:,:] = var.astype('float32')

    nc_out.close()

    if compress:
        cmpdir = os.path.dirname(__file__)
        subprocess.run(cmpdir+'/nccomp.sh ' + output_file, shell = True)
    



def variable_names(varname):
    standard_name = ''
    var_unit = ''
    if(varname == 'thetao'):
        standard_name = 'sea_water_potential_temprature'
        var_unit = 'degC'
    if(varname == 'tos'):
        standard_name = 'sea_surface_temprature'
        var_unit = 'degC'
    if(varname == 'so'):
        standard_name = 'sea_water_salinity'
        var_unit = '1e-3'
    if(varname == 'siconc'):
        standard_name = 'sea_ice_area_fraction'
        var_unit = ''
    if(varname == 'area'):
        standard_name = 'area'
        var_unit = 'm^2'        
    if 'siarea' in varname:
        standard_name = 'sea_ice_area'
        var_unit = '1e6 km2'
    
            
    return standard_name, var_unit
        
    


    
    
