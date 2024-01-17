program vfill2
  
  ! ! cd $HOME/anl_esm/anlpy/tsec/fsrc/  
  ! ! ifort vfill.F90 -I/data25/theme-C/asteroid/include -L/data25/theme-C/asteroid/lib -lgrib -lftool -L/usr/lib64 -lnetcdff  

  implicit none
  include '/usr/include/netcdf.inc'
  integer,parameter:: im = @im@, jm = @jm@
  real(4):: dms = @dms@
  real(4):: lon(im), lat(jm)
  real(4)::  var(im,jm), ww(im,jm)
  real(4):: mskr(im,jm)
  integer:: msk(im,jm)
  character(len=128):: &
    flvar='vartmp.nc', &
    flmsk='msktmp.nc',  &
    flout='vartmp.dat'
  integer:: i, j
  integer:: ncid, status, rhid
  integer:: access
  integer:: iflg
  
  if (access(flvar, " ") .ne. 0) then
     write(6,*) flvar, ' is not exist'
     stop
  endif

  if (access(flmsk, " ") .ne. 0) then
     write(6,*) flmsk, ' is not exist'
     stop
  endif
 
  status = nf_open(flvar, nf_nowrite, ncid) 
  status = nf_inq_varid(ncid, 'lon', rhid) 
  status = nf_get_var_real(ncid, rhid, lon) 
  status = nf_inq_varid(ncid, 'lat', rhid) 
  status = nf_get_var_real(ncid, rhid, lat) 
  status = nf_inq_varid(ncid, 'var', rhid) 
  status = nf_get_var_real(ncid, rhid, var) 
  status = nf_close(ncid)  
  
  status = nf_open(flmsk, nf_nowrite, ncid) 
  status = nf_inq_varid(ncid, 'msk', rhid) 
  status = nf_get_var_real(ncid, rhid, mskr) 
  status = nf_close(ncid)  

  msk = nint(mskr)
  do j=1,jm
     do i=1,im
        if (abs(var(i,j)) > 0.1*dms) var(i,j) = dms
     end do
  end do
  call vfill2(var,lon,lat,msk,ww,im,jm,dms,1,iflg)

  open(10,file=flout,form='unformatted',convert='BIG_ENDIAN')
  write(10) var
  close(10)

end program vfill2

