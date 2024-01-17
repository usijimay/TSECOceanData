program grboutptb
  ! ! cd $HOME/anl_esm/anlpy/tsec/fsrc/  
  ! ! ifort grboutptb.F90 -I/data25/theme-C/asteroid/include -L/data25/theme-C/asteroid/lib -lgrib -lftool -L/usr/lib64 -lnetcdff  

  use grib0
  use grib
  use grib2

  implicit none
  include '/usr/include/netcdf.inc'
  character(256):: flvar, flout
  integer:: im, jm, km, nm
  integer:: iyr, mbgn, mend
  integer:: kpara
  real(4):: dms, prec
  real(4), allocatable:: lon(:), lat(:), depth(:)
  real(4), allocatable:: var(:,:,:,:)
  integer:: i, j, k, n
  integer:: mtout
  integer:: ncid, status, rhid
  integer:: access
  integer:: iflg
  integer:: idate(6)
  real(4):: alon1, alon2, alat1, alat2

  namelist /nml_grboutptb/ flvar, flout, &
            & im, jm, km, nm, iyr, mbgn, mend, kpara, dms, prec

  read(5, nml=nml_grboutptb)

  allocate(lon(im), lat(jm), depth(km))
  allocate(var(im,jm,km,nm))
  
  idate(3)=15
  idate(4)=0
  idate(5)=0
  idate(6)=0

  if (access(flvar, " ") .ne. 0) then
     write(6,*) flvar, ' is not exist'
     stop
  endif

  status = nf_open(flvar, nf_nowrite, ncid) 
  status = nf_inq_varid(ncid, 'lon', rhid) 
  status = nf_get_var_real(ncid, rhid, lon) 
  status = nf_inq_varid(ncid, 'lat', rhid) 
  status = nf_get_var_real(ncid, rhid, lat) 
  status = nf_inq_varid(ncid, 'depth', rhid) 
  status = nf_get_var_real(ncid, rhid, depth) 
  status = nf_inq_varid(ncid, 'var', rhid) 
  status = nf_get_var_real(ncid, rhid, var) 
  status = nf_close(ncid)  

  alon1 = lon(1)
  alon2 = lon(im)
  alat1 = lat(1)
  alat2 = lat(jm)

  do n=1,nm
     do k=1,km
        do j=1,jm
           do i=1,im
              if (abs(var(i,j,k,n)) > 0.1*dms) var(i,j,k,n) = dms
           end do
        end do
     enddo
  enddo

  call grb2open(mtout,flout,'w')
  do n = 1,nm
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
        call grb2write(mtout,idate,var(:,:,k,n),im,jm, &
             alon1, alon2, alat1, alat2, depth(k), &
             KLEVEL=160, KPARA=kpara, DMISS=dms, prec=prec)
     enddo
  end do
  call grbclose(mtout)


end program grboutptb

