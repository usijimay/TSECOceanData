program grbouttspy
  ! ! cd $HOME/anl_esm/anlpy/tsec/fsrc/  
  ! ! ifort grbout2py.F90 -I/data25/theme-C/asteroid/include -L/data25/theme-C/asteroid/lib -lgrib -lftool -L/usr/lib64 -lnetcdff  

  use grib0
  use grib
  use grib2

  implicit none
  include '/usr/include/netcdf.inc'
  ! integer,parameter:: im = @im@, jm = @jm@, km = @km@, nm = @nm@
  ! integer:: iyr = @iyr@, mbgn = @mbgn@, mend = @mend@
  ! real(4):: dms = @dms@
  ! real(4):: lon(im), lat(jm), depth(km)
  ! real(4):: t(im,jm,km,nm), s(im,jm,km,nm)
  ! character(len=256):: &
  !   fltin='ttmp.nc', &
  !   flsin='stmp.nc', &
  !   flout='@flout@'
  character(len=256):: &
    fltin, flsin, flout
  integer:: im, jm, km, nm
  integer:: iyr, mbgn, mend
  real(4):: dms
  real(4), allocatable:: lon(:), lat(:), depth(:)
  real(4), allocatable:: t(:,:,:,:), s(:,:,:,:)
  integer:: i, j, k, n
  integer:: mtout
  integer:: ncid, status, rhid
  integer:: access
  integer:: iflg
  integer:: idate(6)
  real(4):: alon1, alon2, alat1, alat2

  integer:: im, jm, km, nm
  integer:: iyr, mbgn, mend
  real(4):: dms

  namelist /nml_grboutts/ fltin, flsin, flout, &
            & im, jm, km, nm, iyr, mbgn, mend, dms

  read(5, nml=nml_grboutts)

  idate(3)=15
  idate(4)=0
  idate(5)=0
  idate(6)=0
  
  if (access(fltin, " ") .ne. 0) then
     write(6,*) fltin, ' is not exist'
     stop
  endif


  status = nf_open(fltin, nf_nowrite, ncid) 
  status = nf_inq_varid(ncid, 'lon', rhid) 
  status = nf_get_var_real(ncid, rhid, lon) 
  status = nf_inq_varid(ncid, 'lat', rhid) 
  status = nf_get_var_real(ncid, rhid, lat) 
  status = nf_inq_varid(ncid, 'depth', rhid) 
  status = nf_get_var_real(ncid, rhid, depth) 
  status = nf_inq_varid(ncid, 'thetao', rhid) 
  status = nf_get_var_real(ncid, rhid, t) 
  status = nf_close(ncid)  

  if (access(flsin, " ") .ne. 0) then
     write(6,*) flsin, ' is not exist'
     stop
  endif

  status = nf_open(flsin, nf_nowrite, ncid) 
  status = nf_inq_varid(ncid, 'so', rhid) 
  status = nf_get_var_real(ncid, rhid, s) 
  status = nf_close(ncid)  

  alon1 = lon(1)
  alon2 = lon(im)
  alat1 = lat(1)
  alat2 = lat(jm)

  do n=1,nm
     do k=1,km
        do j=1,jm
           do i=1,im
              if (abs(t(i,j,k,n)) > 0.1*dms) t(i,j,k,n) = dms
              if (abs(s(i,j,k,n)) > 0.1*dms) s(i,j,k,n) = dms
           end do
        end do
     enddo
  enddo

  call grb2open(mtout,flout,'w')
  do n=1,nm
     if (mbgn .eq. 0) then
        if (n .eq. 1) then
           idate(1)=iyr-1
           idate(2)= 12
        else if (n .eq. 14) then
           idate(1)=iyr+1
           idate(2)= 1
        else
           idate(1)=iyr
           idate(2)=n-1
        endif
     else
        idate(1)=iyr
        idate(2)=n
     endif

     do k=1,km
        call grb2write(mtout,idate,t(:,:,k,n),im,jm, &
             alon1, alon2, alat1, alat2, depth(k), &
             KLEVEL=160, KPARA=80, DMISS=dms, nbit=16)
     end do
     do k=1,km
        call grb2write(mtout,idate,s(:,:,k,n),im,jm, &
             alon1, alon2, alat1, alat2, depth(k), &
             KLEVEL=160, KPARA=88, DMISS=dms, nbit=16)
     end do
  enddo

  call grbclose(mtout)


end program grbouttspy

