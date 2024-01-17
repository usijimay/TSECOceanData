program vfill4
  ! ! cd $HOME/anl_esm/anlpy/tsec/fsrc/  
  ! ! ifort vfill4.F90 -I/data25/theme-C/asteroid/include -L/data25/theme-C/asteroid/lib -lgrib -lftool -L/usr/lib64 -lnetcdff  

  implicit none
  include '/usr/include/netcdf.inc'
  character(256):: flvar, flmsk, flout
  integer:: im, jm, km, nm
  real(4):: dms
  real(4), allocatable:: lon(:), lat(:)
  real(4), allocatable:: var(:,:,:,:), mskr(:,:,:), ww(:,:)
  integer, allocatable:: msk(:,:,:)
  integer:: i, j, k, n
  integer:: ncid, status, rhid
  integer:: access
  integer:: iflg

  namelist /nml_vfill4/ flvar, flmsk, flout, &
            & im, jm, km, nm, dms

  read(5, nml=nml_vfill4)

  allocate(lon(im), lat(jm))
  allocate(var(im,jm,km,nm), mskr(im,jm,km), ww(im,jm))
  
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
  do n=1,nm
     do k=1,km
        do j=1,jm
           do i=1,im
              if (abs(var(i,j,k,n)) > 0.1*dms) var(i,j,k,n) = dms
           end do
        end do
        call vfill2(var(:,:,k,n),lon,lat,msk(:,:,k),ww,im,jm,dms,1,iflg)
     enddo
  enddo

  open(10,file=flout,form='unformatted',convert='BIG_ENDIAN')
  write(10) var
  close(10)

end program vfill4

