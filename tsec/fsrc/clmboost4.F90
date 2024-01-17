program clmboost4py
  ! ! cd $HOME/anl_esm/anlpy/tsec/fsrc/  
  ! ! ifort clmboost2py.F90 -I/data25/theme-C/asteroid/include -L/data25/theme-C/asteroid/lib -lgrib -lftool -L/usr/lib64 -lnetcdff  

  implicit none
  include '/usr/include/netcdf.inc'
  character(256):: flvar, flmsk, flout
  integer:: im, jm, km, nm
  real(4):: dms
  real(4), allocatable:: lon(:), lat(:)
  real(4), allocatable:: var(:,:,:,:)
  integer:: i, j, k, n
  integer:: ncid, status, rhid
  integer:: access
  integer:: iflg

  namelist /nml_clmboost4/ flvar, flout, &
            & im, jm, km, nm, dms

  read(5, nml=nml_clmboost4)
  
  allocate(lon(im), lat(jm))
  allocate(var(im,jm,km,nm))

  if (access(flvar, " ") .ne. 0) then
     write(6,*) flvar, ' is not exist'
     stop
  endif

 
  status = nf_open(flvar, nf_nowrite, ncid) 
  status = nf_inq_varid(ncid, 'var', rhid) 
  status = nf_get_var_real(ncid, rhid, var) 
  status = nf_close(ncid)  

  do n=1,nm
     do k=1,km
        do j=1,jm
           do i=1,im
              if (abs(var(i,j,k,n)) > 0.1*dms) var(i,j,k,n) = dms
           end do
        end do
     enddo
  enddo

  call clmboost (var, im*jm*km, dms, 0, 0)

  open(10,file=flout,form='unformatted',convert='BIG_ENDIAN')
  write(10) var
  close(10)

end program clmboost4py

