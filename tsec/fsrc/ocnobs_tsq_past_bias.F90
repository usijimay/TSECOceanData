program ocnobs_tsq_past_bias
  
  ! ! cd $HOME/anl_esm/anlpy/tsec/fsrc/  
  ! ! ifort -assume byterecl  -DOPT_GRIB_OUTPUT ocnobs_tsq_past_bias.F90 -I/data25/theme-C/asteroid/include -L/data25/theme-C/asteroid/lib -lgrib -lftool -L/usr/lib64 -lnetcdff  

  use grib0
  use grib
  use grib2

  implicit none

  include '/usr/include/netcdf.inc'
  integer:: imx, jmx, kmx, kmax, im, jm, km, ntmax
  integer:: npin, npout
  integer:: access
  parameter (kmx=61, kmax=52) ! 52 = 3000m MRI-ESM
  parameter (ntmax=83)
  
  parameter  (imx=360, jmx=180)
  parameter  (im =360, jm=180, km=28)
  
  parameter  (npin=100, npout=50)
  
  real(4)::   ALON(im),  ALAT(jm),  BLON(imx),  BLAT(jmx)
  real(8)::   ALON8(im), ALAT8(jm), BLON8(imx), BLAT8(jmx)
  real(4)::   &
    depA(km) = (/0.,  10.,  20.,  30.,  50.,  75., 100., 125.,  150.,  200., &
                250., 300., 400., 500., 600., 700., 800., 900., 1000., 1100., &
                1200., 1300., 1400., 1500., 1750.,2000., 2500., 3000./), &
    depB(kmx) = (/ & 
            1.0000,    3.5000,    6.5000,   10.0000,   15.00000,  &
           22.0000,   30.5000,   40.0000,   50.0000,   60.00000,  & 
           70.0000,   80.0000,   90.0000,  100.0000,  110.00000,  & 
          120.0000,  130.0000,  140.0000,  150.0000,  160.00000,  & 
          170.0000,  180.0000,  190.0000,  200.0000,  212.50000,  & 
          230.0000,  250.0000,  272.5000,  300.0000,  330.00000,  & 
          362.5000,  400.0000,  440.0000,  485.0000,  540.00000,  & 
          600.0000,  665.0000,  740.0000,  820.0000,  905.00000,  & 
          1000.0000, 1100.0000, 1212.5000, 1350.0000, 1500.00000, &
          1650.0000, 1812.5000, 2000.0000, 2225.0000, 2475.00000, &
          2725.0000, 3000.0000, 3300.0000, 3600.0000, 3900.00000, &
          4200.0000, 4550.0000, 4975.0000, 5500.0000, 6150.00000, &
          6525.0000/)

  real(4)::   ddz(kmax)
  integer::   MSKA(im, jm, km), kz(kmax)
  integer::   MSKB(imx,jmx,kmx)
  integer:: iyear, iyr
  integer:: iyrs = 1950, iyre = 2021, iyrb = 1957, iyrb0 = 1957, ytrs = 2, nesm = 1  
  real(4)::  ttrnd(im,jm,km), ttrnds(im,jm)
  real(4)::  tam(1:ntmax,12), sam(1:ntmax,12)
  real(4)::  tgw(im,jm,kmax,12), sgw(im,jm,kmax,12)
  real(4)::  tclm(imx,jmx,kmax,12), sclm(imx,jmx,kmax,12)
  real(4)::  tclmd(imx,jmx,km,12), sclmd(imx,jmx,km,12)
  real(4)::  ttrs(imx,jmx,km,12), strs(imx,jmx,km,12)
  real(4)::  tain(imx,jmx,km,12), sain(imx,jmx,km,12), &
             taina(imx,jmx,km,12), saina(imx,jmx,km,12), &
             tainb(imx,jmx,km,12), sainb(imx,jmx,km,12)
  real(4)::  tclmC(im,jm,kmax,12), sclmC(im,jm,kmax,12)
  real(4)::  tclmbst(im,jm,kmax,12), sclmbst(im,jm,kmax,12)
  real(4)::  tbias(im,jm,kmax,12), sbias(im,jm,kmax,12)
  real(4)::  sst(im,jm,12), ice(im,jm,12)
  real(4)::  wt(im,jm,km), ws(im,jm,km), wsst(im,jm), wice(im,jm), &
    wp0(im,jm),wp(im,jm,npout),wpi0(im,jm),wpi(im,jm,npout), &
    xt(im,jm,kmx), xs(im,jm,kmx), &
    wbt(imx,jmx,kmax), wbs(imx,jmx,kmax),wbi(imx,jmx), &
    wbp(imx,jmx,npout),wbpi(imx,jmx,npout), & 
    ww(im,jm)
  real(8)::   w8(im+2,jm,km,2), dms8, TOPO8, & 
    Temp, Sal, Pres, Ocean_Dep_Pres, Ocean_PTemp
  integer::  idate(6)
  
  real(4):: tmpt(im,jm,km,12), tmps(im,jm,km,12)
  character(len=256):: &
    ! flsst='/data38/theme-C/usijimay/obs/SeaIce/COBESIC2_v2.9.2/grib2/sst-glb.YYYY.dat', &
    ! flsst='/data38/theme-C/usijimay/obs/SeaIce/COBESIC2_JMA/grib2/cobe-sst2.YYYY.grb2', &
    ! flsst='/data38/theme-C/usijimay/obs/SST/COBESST2_CLIMSRV/grib2/cobe-sst2.YYYY.grb2', &
    flsst='/data38/theme-C/usijimay/obs/SST/COBESST2_CLIMSRV/netCDF/cobe-sst2.YYYY.nc', &
    flptb='/data38/theme-C/usijimay/TSE-C/perturb/sst-glb-perturb.YYYY.dat', &        
    flgrd='/data38/theme-C/usijimay/TSE-C/cnst/grids4enkf-1x1.dat', & 
#ifdef OPT_GRIB_OUTPUT
    flout='/data38/theme-C/usijimay/TSE-C/input/PAST_BIAS/FORA-Proj_dev/ProjD-7.5_1x1_YYYY.grb2', &
    floutptb='/data38/theme-C/usijimay/TSE-C/input/PAST_BIAS/FORA-Proj_dev/cobe-sst2_ptb_1x1_YYYY.grb2', &
    flouti='/data38/theme-C/usijimay/TSE-C/input/PAST_BIAS/FORA-Proj_dev/cobe-sic2_1x1_YYYY.grb2', &
    floutip='/data38/theme-C/usijimay/TSE-C/input/PAST_BIAS/FORA-Proj_dev/cobe-sic2_ptb_1x1_YYYY.grb2', &
#else
    flout='/data38/theme-C/usijimay/TSE-C/input/PAST_BIAS/FORA-Proj/ProjD-7.5_1x1.YYYY', &
    floutptb='/data38/theme-C/usijimay/TSE-C/input/PAST_BIAS/FORA-Proj/cobe-sst2_ptb_1x1.YYYY', &
    flouti='/data38/theme-C/usijimay/TSE-C/input/PAST_BIAS/FORA-Proj/cobe-sic2_1x1.YYYY', &
    floutip='/data38/theme-C/usijimay/TSE-C/input/PAST_BIAS/FORA-Proj/cobe-sic2_ptb_1x1.YYYY', &        
#endif
    flmskA='/data38/theme-C/usijimay/TSE-C/cnst/seanum.grb', &    
    fltanm='/data38/theme-C/usijimay/TSE-C/IntVrb/EMS09_1855-2030/ptempa.YYYY', &
    flsanm='/data38/theme-C/usijimay/TSE-C/IntVrb/EMS09_1855-2030/sala.YYYY', &
    fltclm = '/data38/theme-C/usijimay/TSE-C/CMIP_trend/EMS09/ssp245/thetao_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2030_r1961-2020.YYYY', &
    flsclm = '/data38/theme-C/usijimay/TSE-C/CMIP_trend/EMS09/ssp245/so_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2030_r1961-2020.YYYY', &
    fltbias = '/data38/theme-C/usijimay/TSE-C/BIAS/FORA-Proj/hs_t_bias.1982-2016', &
    flsbias = '/data38/theme-C/usijimay/TSE-C/BIAS/FORA-Proj/hs_s_bias.1982-2016'

  integer:: imxw, jmxw
  integer:: i, i1, i2, ii, iflg, iret, j, j1, j2, jj, &
            k, kk, k0, kp, komp_clim, ksub_trend, kaddgw, ne, nl
  integer:: last, &
       m, mon, mo, mt, mtsc, mssc, mtsst, mtin, &
       mtout, mtouti, mtoutip, mtptb, mtoutptb, &
       mtouta, mtoutia, mtoutipa, mtptba, mtoutptba, &
       mtoutb, mtoutib, mtoutipb, mtptbb, mtoutptbb, &
       miss, nodata, IDTYDY 
  integer:: nelm3d, nelm2d
  integer:: mbgn, mend
  integer:: ko, koi, koip, kop, ks, kti, ksi, kitanm, kisanm, kitclm, kisclm, koutn, kout, ktgw, ktsc, ksgw, kssc
  real(4):: dd1, dd2, dt, sums, sumt, smp, si, sm, ss, wei, avt, rt
  real(4):: dms = 1.e31
  real(4):: alon1=0.5, alon2=359.5, alat1=-89.5, alat2=89.5
  integer:: ncid, status, rhid
  real:: add_offset, sfac
  integer:: start_nc(4), count_nc(4)
  

 ! ! ------------- configulation -------------
  dms8=dms  
  do i=1,im
    alon8(i)=  0.5+float(i-1)
  end do
  alon=alon8
  do j=1,jm
    alat8(j)=-89.5+float(j-1)
  end do
  alat=alat8
  
  if (access(flmskA, " ") .ne. 0) then
    write(6,*) flmskA, ' is not exist'
    stop
  endif

#ifdef GRIB1_IO
  call grbopen(mt,flmskA,'R')
  call grbskip(mt,2)
#else
  call grbfop (mt,flmskA,'R')
  call grbskp (mt,2)
#endif
  do k=1,km
#ifdef GRIB1_IO
    call grbread(mt,idate,wt(1,1,k),DMISS=-99.0)
#else
    call gribi3 (mt,idate,wt(1,1,k),im*jm,-99.0, iret)
#endif
  end do
  mskA=nint(wt)
  call grbclose(mt)
  
  if (access(flgrd, " ") .ne. 0) then
    write(6,*) flgrd, ' is not exist'
    stop
  endif

  open(10,file=flgrd,form='unformatted',convert='BIG_ENDIAN')
  
  read(10) IMXw,  JMXw, BLON8,  BLAT8,  (TOPO8,i=1,imx*jmx), MSKB
  BLON=BLON8
  BLAT=BLAT8
  
  k0=2
  ddz=0
  kz=0
  do k=1,kmax-1
1011 if(depB(k).le.depA(k0)) then
      kz(k)=k0-1
      ddz(k)=(depB(k)-depA(k0-1))/(depA(k0)-depA(k0-1))
      print *,k,kz(k),ddz(k)
    else
      k0=k0+1
      if(k0.gt.km) exit
      goto 1011
    endif
  end do
  kz (kmax)=km-1
  ddz(kmax)=1.0  
  ! ! ------------- configulation ------------- ! !



  ! ! ------------- read climatological data & bias data ------------- ! !
 
  ! if (access(fltclm, " ") .ne. 0) then
  !   write(6,*) fltclm, ' is not exist'
  !   stop
  ! endif

  ! if (access(flsclm, " ") .ne. 0) then
  !   write(6,*) flsclm, ' is not exist'
  !   stop
  ! endif
 

  ! open(101,file=fltclm,form='unformatted')
  ! open(102,file=flsclm,form='unformatted')
  
  ! tclmC=dms
  ! sclmC=dms
  ! MISS=0
  
  ! do m=1,12
  !   do j=1,jm
  !     read(101) ((w8(i,j,k,1),i=1,im+2),k=1,km)
  !     read(102) ((w8(i,j,k,2),i=1,im+2),k=1,km)
  !   end do
  !   xt=dms
  !   xs=dms
  !   do k=1,kmax
  !      kk=kz(k)
  !      dd1=1.-ddz(k)
  !      dd2=   ddz(k)
  !      do j=1,jm
  !         do i=1,im
  !            if(mskA(i,j,kk+1).eq.0) cycle
  !            ! xt(i,j,k)=(w8(i,j,kk,1)+tclmd(i,j,kk,m))*dd1+(w8(i,j,kk+1,1)+tclmd(i,j,kk,m))*dd2
  !            xt(i,j,k)=w8(i,j,kk,1)*dd1+w8(i,j,kk+1,1)*dd2
  !            xs(i,j,k)=w8(i,j,kk,2)*dd1+w8(i,j,kk+1,2)*dd2          
  !         end do
  !      end do
  !   end do
    
  !   do k=1,kmax
  !      tclmC(1:imx,1:jmx,k,m)=xt(1:imx,1:jmx,k)
  !      sclmC(1:imx,1:jmx,k,m)=xs(1:imx,1:jmx,k)
       
  !      call vfill2(tclmC(1,1,k,m),blon,blat,mskB(1,1,k),ww,imx,jmx,dms,1,iflg)
  !      call vfill2(sclmC(1,1,k,m),blon,blat,mskB(1,1,k),ww,imx,jmx,dms,1,iflg)

  !       do j=1,jmx
  !         Pres=Ocean_Dep_Pres(dble(depB(k)),dble(blat(j)))
  !         do i=1,imx
  !           if(mskB(i,j,k).eq.0) then
  !             tclmC(i,j,k,m) = dms
  !           else
  !             Temp=Ocean_PTemp(dble(tclmC(i,j,k,m)), dble(sclmC(i,j,k,m)), Pres)
  !             tclmC(i,j,k,m) = Temp
  !           endif
  !         end do
  !       end do

  !     !     Check missing
  !     do J=1,jmx
  !       do I=1,imx
  !         if(mskB(i,j,k).eq.1.and.tclmC(i,j,k,m).eq.dms) then
  !           MISS=MISS+1
  !         endif
  !       end do
  !     end do
  !   end do
  ! end do
  
  ! close (101)
  ! close (102)

  ! print *,"No. of missing ",MISS
  ! call rstat(' original clm t',tclmC,imx,jmx,dms)
  ! call rstat(' original clm s',sclmC,imx,jmx,dms)


  if (access(fltbias, " ") .ne. 0) then
     write(6,*) fltbias, ' is not exist'
     stop
  endif
  write(6,*) fltbias

  if (access(flsbias, " ") .ne. 0) then
     write(6,*) flsbias, ' is not exist'
     stop
  endif
  write(6,*) flsbias
 
  status = nf_open(fltbias, nf_nowrite, ncid) 
  status = nf_inq_varid(ncid, 'thetao', rhid) 
  status = nf_get_var_real(ncid, rhid, tbias) 
  status = nf_close(ncid)  
  
  status = nf_open(flsbias, nf_nowrite, ncid) 
  status = nf_inq_varid(ncid, 'so', rhid) 
  status = nf_get_var_real(ncid, rhid, sbias) 
  status = nf_close(ncid)  

  do m = 1, 12
     do k=1,kmax
        do j=1,jm
           do i=1,im
              if (abs(tbias(i,j,k,m)) > 1.e3) tbias(i,j,k,m) = dms
              if (abs(sbias(i,j,k,m)) > 1.e3) sbias(i,j,k,m) = dms
              if (mskB(i,j,k).eq.0) then
                 tbias(i,j,k,m) = dms
                 sbias(i,j,k,m) = dms
              endif
           end do
        end do
        call vfill2(tbias(1,1,k,m),blon,blat,mskB(1,1,k),ww,imx,jmx,dms,1,iflg)
        call vfill2(sbias(1,1,k,m),blon,blat,mskB(1,1,k),ww,imx,jmx,dms,1,iflg)
     end do
  enddo

  ! ! tclmbst = tclmC - tbias
  ! ! sclmbst = sclmC - sbias

  ! tclmbst = tclmC + tbias
  ! sclmbst = sclmC + sbias


  ! do m = 1, 12
  !    do k=1,kmax
  !       do j=1,jm
  !          do i=1,im
  !             if (abs(tclmbst(i,j,k,m)) > 1.e3) tclmbst(i,j,k,m) = dms
  !             if (abs(sclmbst(i,j,k,m)) > 1.e3) sclmbst(i,j,k,m) = dms
  !             if (mskB(i,j,k).eq.0) then
  !                tclmbst(i,j,k,m) = dms
  !                sclmbst(i,j,k,m) = dms
  !             endif
  !          end do
  !       end do
  !       call vfill2(tclmbst(1,1,k,m),blon,blat,mskB(1,1,k),ww,imx,jmx,dms,1,iflg)
  !       call vfill2(sclmbst(1,1,k,m),blon,blat,mskB(1,1,k),ww,imx,jmx,dms,1,iflg)
  !    end do
  ! enddo

  ! call clmboost (tclmbst, imx*jmx*kmax, dms, 0, 0)
  ! call clmboost (sclmbst, imx*jmx*kmax, dms, 0, 0)

  ! call rstat(' boosted clm t',tclmbst,imx,jmx,dms)
  ! call rstat(' boosted clm s',sclmbst,imx,jmx,dms)

  ! ! ------------- read climatological data ------------- ! !
  ks=index(flsst,'YYYY')
  kp=index(flptb,'YYYY')  
  kout=index(flout, 'YYYY')
  ! koutn=index(flout, 'NNN')
  kitclm=index(fltclm, 'YYYY')
  kisclm=index(flsclm, 'YYYY')
  kitanm=index(fltanm, 'YYYY')
  kisanm=index(flsanm, 'YYYY')
  kop=index(floutptb,'YYYY')
  koi=index(flouti,'YYYY')
  koip=index(floutip,'YYYY')  
  ! ! ------------- read anomaly data & convert to Potential temperature------------- ! !
    
  
  do iyr = iyrs-1, iyre+1
     
     if (iyr .eq. iyrs-1) then
        mbgn = 12
        mend = 12
     else if (iyr .eq. iyre+1) then
        mbgn = 1
        mend = 1
     else
        mbgn = 1
        mend = 12
     endif

     if ((iyrs .le. iyr) .and. (iyr .le. iyre)) then  
#ifdef OPT_GRIB_OUTPUT
        write(flout(kout:kout+3),'(I4.4)') iyr
        call grb2open(mtout,flout,'w')
        write(floutptb(kop:kop+3),'(I4.4)') iyr
        call grb2open(mtoutptb,floutptb,'w')
        
        write(flouti(koi:koi+3),'(I4.4)') iyr
        call grb2open(mtouti,flouti,'w')
        
        write(floutip(koip:koip+3),'(I4.4)') iyr
        call grb2open(mtoutip,floutip,'w')
        
        if (mod(iyr,2) .eq. 0) then
           mtouta = mtout
           mtoutptba = mtoutptb
           mtoutia = mtouti
           mtoutipa = mtoutip               
        else
           mtoutb = mtout
           mtoutptbb = mtoutptb
           mtoutib = mtouti
           mtoutipb = mtoutip                       
        endif
        
        do k=1,kmax
           call grb2write(mtout,idate,wbt(1,1,k),imx,jmx, &
                alon1, alon2, alat1, alat2, depB(k), &
                KLEVEL=160, KPARA=80, DMISS=dms, nbit=16)
        end do
        
        do k=1,kmax
           call grb2write(mtout,idate,wbs(1,1,k),imx,jmx, &
                alon1, alon2, alat1, alat2, depB(k), &
                KLEVEL=160, KPARA=88, DMISS=dms, nbit=16)
        end do
        
        call grb2write(mtouti,idate,wbi,imx,jmx, &
             alon1, alon2, alat1, alat2, 0.0, &
             KLEVEL=160, KPARA=91, DMISS=dms, prec=0.01)
        
        do k=1,npout
           call grb2write(mtoutptb,idate,wbp(1,1,k),imx,jmx, &
                alon1, alon2, alat1, alat2,  float(k), &
                KLEVEL=160, KPARA=1, DMISS=dms, prec=0.001)
           call grb2write(mtoutip,idate,wbpi(1,1,k),imx,jmx, &
                alon1, alon2, alat1, alat2,  float(k), &
                KLEVEL=160, KPARA=191, DMISS=dms, prec=0.01)
        end do
#else
        mtouta=601
        mtoutptba=602      
        mtoutia=603
        mtoutipa=604
        mtoutb=701
        mtoutptbb=702      
        mtoutib=703
        mtoutipb=704      
        if (mod(iyr,2) .eq. 0) then
           mtout = mtouta
           mtoutptb = mtoutptba
           mtouti = mtoutia
           mtoutip = mtoutipa        
        else
           mtout = mtoutb
           mtoutptb = mtoutptbb
           mtouti = mtoutib
           mtoutip = mtoutipb    
        endif
        
        write(flout(kout:kout+3),'(I4.4)') iyr
        open(mtout,file=flout,form='unformatted',convert='BIG_ENDIAN')
        
        write(floutptb(kop:kop+3),'(I4.4)') iyr
        open(mtoutptb,file=floutptb,form='unformatted',convert='BIG_ENDIAN')
        
        write(flouti(koi:koi+3),'(I4.4)') iyr
        open(mtouti,file=flouti,form='unformatted',convert='BIG_ENDIAN')
        
        write(floutip(koip:koip+3),'(I4.4)') iyr
        open(mtoutip,file=floutip,form='unformatted',convert='BIG_ENDIAN')
        
        do k=1,kmax
           write (mtout) (idate(i),i=1,3), ((wbt(i,j,k),i=1,imx),j=1,jmx)
        end do
        
        do k=1,kmax
           write (mtout) (idate(i),i=1,3), ((wbs(i,j,k),i=1,imx),j=1,jmx)
        end do
     
        write (mtouti) (idate(i),i=1,3), wbi
     
        do k=1,npout
           write (mtoutptb) (idate(i),i=1,3), ((wbp(i,j,k),i=1,imx),j=1,jmx)
           write (mtoutip) (idate(i),i=1,3), ((wbpi(i,j,k),i=1,imx),j=1,jmx)
        end do
#  endif
     endif
     idate(1)=iyr
     idate(3)=15
     idate(4)=0
     idate(5)=0
     

     write(fltclm(kitclm:kitclm+3),'(I4.4)') iyr
     write(flsclm(kisclm:kisclm+3),'(I4.4)') iyr
     
     if (access(fltclm, " ") .ne. 0) then
        write(6,*) fltclm, ' is not exist'
        stop
     endif
     
     if (access(flsclm, " ") .ne. 0) then
        write(6,*) flsclm, ' is not exist'
        stop
     endif
     
     status = nf_open(fltclm, nf_nowrite, ncid) 
     status = nf_inq_varid(ncid, 'thetao', rhid) 
     status = nf_get_var_real(ncid, rhid, tclmd) 
     status = nf_close(ncid)  
     
     status = nf_open(flsclm, nf_nowrite, ncid) 
     status = nf_inq_varid(ncid, 'so', rhid) 
     status = nf_get_var_real(ncid, rhid, sclmd) 
     status = nf_close(ncid)  
    
     do m = 1, 12
        xt=dms
        xs=dms
        do k=1,kmax
           kk=kz(k)
           dd1=1.-ddz(k)
           dd2=   ddz(k)
           do j=1,jm
              do i=1,im
                 if (abs(tclmd(i,j,kk,m)) > 1.e3) tclmd(i,j,kk,m) = dms
                 if (abs(sclmd(i,j,kk,m)) > 1.e3) sclmd(i,j,kk,m) = dms
                 if (abs(tclmd(i,j,kk+1,m)) > 1.e3) tclmd(i,j,kk+1,m) = dms
                 if (abs(sclmd(i,j,kk+1,m)) > 1.e3) sclmd(i,j,kk+1,m) = dms            
                 
                 ! if (mskA(i,j,kk).eq.0) cycle
                 if (tclmd(i,j,kk,m).eq.dms) cycle
                 if (sclmd(i,j,kk,m).eq.dms) cycle
                 
                 ! if (mskA(i,j,kk+1).eq.0) cycle
                 if (tclmd(i,j,kk+1,m).eq.dms) cycle
                 if (sclmd(i,j,kk+1,m).eq.dms) cycle

                 xt(i,j,k)=tclmd(i,j,kk,m)*dd1+tclmd(i,j,kk,m)*dd2
                 xs(i,j,k)=sclmd(i,j,kk,m)*dd1+sclmd(i,j,kk,m)*dd2
              end do
           end do
        end do

        xt(:,:,1) = tclmd(:,:,1,m)
        
        do k=1,kmax
           tclmC(1:imx,1:jmx,k,m)=xt(1:imx,1:jmx,k)
           sclmC(1:imx,1:jmx,k,m)=xs(1:imx,1:jmx,k)
           
           call vfill2(tclmC(1,1,k,m),blon,blat,mskB(1,1,k),ww,imx,jmx,dms,1,iflg)
           call vfill2(sclmC(1,1,k,m),blon,blat,mskB(1,1,k),ww,imx,jmx,dms,1,iflg)
           
           do j=1,jmx
              do i=1,imx
                 if(mskB(i,j,k).eq.0) then
                    tclmC(i,j,k,m) = dms
                    sclmC(i,j,k,m) = dms
                 endif
              end do
           end do
           
           !     Check missing
           do J=1,jmx
              do I=1,imx
                 if(mskB(i,j,k).eq.1.and.tclmC(i,j,k,m).eq.dms) then
                    MISS=MISS+1
                 endif
              end do
           end do
        end do
     enddo

     tclmbst = tclmC + tbias
     sclmbst = sclmC + sbias     

     do m = 1, 12
        do k=1,kmax
           do j=1,jm
              do i=1,im
                 if (abs(tclmbst(i,j,k,m)) > 1.e3) tclmbst(i,j,k,m) = dms
                 if (abs(sclmbst(i,j,k,m)) > 1.e3) sclmbst(i,j,k,m) = dms
                 if (mskB(i,j,k).eq.0) then
                    tclmbst(i,j,k,m) = dms
                    sclmbst(i,j,k,m) = dms
                 endif
              end do
           end do
           call vfill2(tclmbst(1,1,k,m),blon,blat,mskB(1,1,k),ww,imx,jmx,dms,1,iflg)
           call vfill2(sclmbst(1,1,k,m),blon,blat,mskB(1,1,k),ww,imx,jmx,dms,1,iflg)
        end do
     enddo     

     call clmboost (tclmbst, imx*jmx*kmax, dms, 0, 0)
     call clmboost (sclmbst, imx*jmx*kmax, dms, 0, 0)
     
     call rstat(' boosted clm t',tclmbst,imx,jmx,dms)
     call rstat(' boosted clm s',sclmbst,imx,jmx,dms)

     write(fltanm(kitanm:kitanm+3),'(I4.4)') iyr
     write(flsanm(kisanm:kisanm+3),'(I4.4)') iyr
     
     if (access(fltanm, " ") .ne. 0) then
        write(6,*) fltanm, ' is not exist'
        stop
     endif
     
     if (access(flsanm, " ") .ne. 0) then
        write(6,*) flsanm, ' is not exist'
        stop
     endif
     
     status = nf_open(fltanm, nf_nowrite, ncid)
     status = nf_inq_varid(ncid, 'thetao', rhid)
     status = nf_get_var_real(ncid, rhid, tain)
     status = nf_close(ncid)
     
     status = nf_open(flsanm, nf_nowrite, ncid) 
     status = nf_inq_varid(ncid, 'so', rhid) 
     status = nf_get_var_real(ncid, rhid, sain) 
     status = nf_close(ncid)  
     
     write(flsst(ks:ks+3),'(I4.4)') iyr
     write(flptb(kp:kp+3),'(I4.4)') iyr
     
     if (access(flsst, " ") .ne. 0) then
        write(6,*) flsst, ' is not exist'
        stop
     endif
     if (access(flptb, " ") .ne. 0) then
        write(6,*) flptb, ' is not exist'
        stop
     endif

     ! call grbfop(mtsst, flsst, 'r')    

     status = nf_open(flsst, nf_nowrite, ncid)
     ! status = nf_inq_varid(ncid, 'tos', rhid)
     ! status = nf_get_var_real(ncid, rhid, sst)
     status = nf_inq_varid(ncid, 'siconc', rhid)
     status = nf_get_var_real(ncid, rhid, ice)
     status = nf_close(ncid)
     
     call grbfop(mtptb, flptb, 'r')

     
     do m = mbgn, mend
        idate(2)=m
    
        xt=dms
        xs=dms
        do k=1,kmax
           kk=kz(k)
           dd1=1.-ddz(k)
           dd2=   ddz(k)
           do j=1,jm
              do i=1,im
                 if (abs(tain(i,j,kk,m)) > 1.e3) tain(i,j,kk,m) = dms
                 if (abs(sain(i,j,kk,m)) > 1.e3) sain(i,j,kk,m) = dms
                 if (abs(tain(i,j,kk+1,m)) > 1.e3) tain(i,j,kk+1,m) = dms
                 if (abs(sain(i,j,kk+1,m)) > 1.e3) sain(i,j,kk+1,m) = dms            
                 
                 if (mskA(i,j,kk).eq.0) cycle
                 if (tain(i,j,kk,m).eq.dms) cycle
                 if (sain(i,j,kk,m).eq.dms) cycle
                 
                 if (mskA(i,j,kk+1).eq.0) cycle
                 if (tain(i,j,kk+1,m).eq.dms) cycle
                 if (sain(i,j,kk+1,m).eq.dms) cycle
                 
                 ! xt(i,j,k)=(w8(i,j,kk,1)+tain(i,j,kk,m))*dd1+(w8(i,j,kk+1,1)+tain(i,j,kk,m))*dd2
                 xt(i,j,k)=tain(i,j,kk,m)*dd1+tain(i,j,kk+1,m)*dd2
                 xs(i,j,k)=sain(i,j,kk,m)*dd1+sain(i,j,kk+1,m)*dd2
              end do
           end do
        end do
        
        xt(:,:,1) = tain(:,:,1,m)

        wbt=dms
        wbs=dms
        do k=1,kmax
           wbt(1:imx,1:jmx,k)=xt(1:imx,1:jmx,k)
           wbs(1:imx,1:jmx,k)=xs(1:imx,1:jmx,k)
           call vfill2(wbt(1,1,k),blon,blat,mskB(1,1,k),ww,imx,jmx,dms,1,iflg)
           call vfill2(wbs(1,1,k),blon,blat,mskB(1,1,k),ww,imx,jmx,dms,1,iflg)
           do j=1,jmx
              ! Pres=Ocean_Dep_Pres(dble(depB(k)),dble(blat(j)))
              do i=1,imx
                 if(mskB(i,j,k).eq.0) then
                    wbt(i,j,k) = dms
                    wbs(i,j,k) = dms
                 else
                    ! wbt(i,j,k)=wbt(i,j,k)-tclmC(i,j,k,m)+tclmbst(i,j,k,m)
                    ! wbs(i,j,k)=wbs(i,j,k)-sclmC(i,j,k,m)+sclmbst(i,j,k,m)
                    wbt(i,j,k)=wbt(i,j,k)+tclmbst(i,j,k,m)
                    wbs(i,j,k)=wbs(i,j,k)+sclmbst(i,j,k,m)
                    ! Temp=Ocean_PTemp(dble(wbt(i,j,k)+tclmC(i,j,k,m)), dble(wbs(i,j,k)), Pres)
                    ! wbt(i,j,k)=Temp
                 endif
              end do
           end do
        end do
        
        ! call rstat('wbt',wbt,imx,jmx,dms)
        
        !     Check missing
        MISS = 0
        do J=1,jmx
           do I=1,imx
              if(mskB(i,j,k).eq.1.and.wbt(i,j,k).eq.dms) then
                 MISS=MISS+1
              endif
           end do
        end do
        print *,"No. of missing ",MISS
        
        ! call gribi3 (mtsst,idate,wsst,im*jm,dms, iret)
        ! call grbskp (mtsst,2)
        ! call gribi3 (mtsst,idate,wice,im*jm,dms, iret)
        ! call grbskp (mtsst,1)
        
        ! call gribi3 (mtsst,idate,wsst,im*jm,dms, iret)
        ! call gribi3 (mtsst,idate,wice,im*jm,dms, iret)
        ! call grbskp (mtsst,1)      
        
        ! call grbread(mtsst,idate,wsst,DMISS=dms)
        ! call grbread(mtsst,idate,wice,DMISS=dms)
        ! call grbskip(mtsst,1)

        ! wice = ice(:,:,m)
        ! write(6,*) wsst(180,90)
        ! write(6,*) wice(180,170)        
        
        ! wbi(1:imx,1:jmx)=wice(1:imx,1:jmx)      
        wbi(1:imx,1:jmx)=ice(1:imx,1:jmx,m)      
        do j=1,jmx
           do i=1,imx
              ! if(mskb(i,j,1).eq.0) then
              !   wbi(i,j)=dms
              ! else if ((1. < wbi(i,j)) .and. (wbi(i,j) < 2.)) then
              !   wbi(i,j) = 1.
              ! else if ((-1. < wbi(i,j)) .and. (wbi(i,j) < 0.)) then
              !   wbi(i,j) = 0.            
              ! else if ((wbi(i,j) < -1.) .or. (2. < wbi(i,j))) then
              !   wbi(i,j)=dms            
              ! endif
              if (abs(wbi(i,j)) .gt. 1.5) wbi(i,j) = dms          
              if (mskB(i,j,1).eq.0) wbi(i,j) = dms                 
              if ((1. < wbi(i,j)) .and. (wbi(i,j) < 1.5)) wbi(i,j) = 1.
              if ((-1.5 < wbi(i,j)) .and. (wbi(i,j) < 0.)) wbi(i,j) = 0.
           end do
        end do
        call vfill2(wbi,blon,blat,mskb,ww,imx,jmx,dms,1,iflg)
        
        ! call rstat('sst',wsst,imx,jmx,dms)
        ! call rstat('ice',wice,imx,jmx,dms)      
        ! call rstat('Bi',wbi,imx,jmx,dms)
        
        call gribi3 (mtptb,idate,wp0, im*jm, dms, iret)
        call gribi3 (mtptb,idate,wpi0, im*jm, dms, iret)
        
        
        do k=1,npout
           call gribi3 (mtptb,idate,wp(1,1,k),im*jm,dms,iret)
           call gribi3 (mtptb,idate,wpi(1,1,k),im*jm,dms,iret)
           wp (:,:,k)=wp (:,:,k)-wp0(:,:)
           wpi(:,:,k)=wpi(:,:,k)-wpi0(:,:)
        end do
        call grbskp (mtptb,(npin-npout)*2)
        
        wbp=dms
        wbpi=dms
        do k=1,npout
           wbp (1:imx,1:jmx,k)=wp (1:imx,1:jmx,k)
           wbpi(1:imx,1:jmx,k)=wpi(1:imx,1:jmx,k)
           ! call vfill2(wbp (1,1,k),blon,blat,mskB,ww,imx,jmx,dms,1,iflg)
           ! call vfill2(wbpi(1,1,k),blon,blat,mskB,ww,imx,jmx,dms,1,iflg)
           do j=1,jmx
              do i=1,imx
                 if(mskB(i,j,1).eq.0) then
                    wbp (i,j,k)=dms
                    wbpi(i,j,k)=dms
                 endif
              end do
           end do
           call vfill2(wbp (1,1,k),blon,blat,mskB,ww,imx,jmx,dms,1,iflg)
           call vfill2(wbpi(1,1,k),blon,blat,mskB,ww,imx,jmx,dms,1,iflg)
        enddo
     
        ! call rstat('wbp',wbp,imx,jmx,dms)
        ! call rstat('wbpi',wbpi,imx,jmx,dms)            

        if ((iyrs .le. iyr) .and. (iyr .le. iyre)) then  
#ifdef OPT_GRIB_OUTPUT
           if ((m .eq.  1) .and. (iyr .ne. iyrs)) then        
           ! if (m .eq. 1) then
              if (mod(iyr,2) .eq. 0) then
                 mtout = mtoutb
                 mtoutptb = mtoutptbb
                 mtouti = mtoutib
                 mtoutip = mtoutipb                                                   
              else
                 mtout = mtouta
                 mtoutptb = mtoutptba
                 mtouti = mtoutia
                 mtoutip = mtoutipa                                       
              endif              
              
              do k=1,kmax
                 call grb2write(mtout,idate,wbt(1,1,k),imx,jmx, &
                      alon1, alon2, alat1, alat2, depB(k), &
                      KLEVEL=160, KPARA=80, DMISS=dms, nbit=16)
              end do
              
              do k=1,kmax
                 call grb2write(mtout,idate,wbs(1,1,k),imx,jmx, &
                      alon1, alon2, alat1, alat2, depB(k), &
                      KLEVEL=160, KPARA=88, DMISS=dms, nbit=16)
              end do
              
              call grb2write(mtouti,idate,wbi,imx,jmx, &
                   alon1, alon2, alat1, alat2, 0.0, &
                   KLEVEL=160, KPARA=91, DMISS=dms, prec=0.01)
              
              do k=1,npout
                 call grb2write(mtoutptb,idate,wbp(1,1,k),imx,jmx, &
                      alon1, alon2, alat1, alat2,  float(k), &
                      KLEVEL=160, KPARA=1, DMISS=dms, prec=0.001)
                 call grb2write(mtoutip,idate,wbpi(1,1,k),imx,jmx, &
                      alon1, alon2, alat1, alat2,  float(k), &
                      KLEVEL=160, KPARA=191, DMISS=dms, prec=0.01)
              end do
              
              call grb2close(mtout)
              call grb2close(mtouti)
              call grb2close(mtoutptb)
              call grb2close(mtoutip)                    
           endif
           
           if (mod(iyr,2) .eq. 0) then
              mtout = mtouta
              mtoutptb = mtoutptba
              mtouti = mtoutia
              mtoutip = mtoutipa                                   
           else
              mtout = mtoutb
              mtoutptb = mtoutptbb
              mtouti = mtoutib
              mtoutip = mtoutipb                                               
           endif
           do k=1,kmax
              call grb2write(mtout,idate,wbt(1,1,k),imx,jmx, &
                   alon1, alon2, alat1, alat2, depB(k), &
                   KLEVEL=160, KPARA=80, DMISS=dms, nbit=16)
           end do
           
           do k=1,kmax
              call grb2write(mtout,idate,wbs(1,1,k),imx,jmx, &
                   alon1, alon2, alat1, alat2, depB(k), &
                   KLEVEL=160, KPARA=88, DMISS=dms, nbit=16)
           end do
           
           call grb2write(mtouti,idate,wbi,imx,jmx, &
                alon1, alon2, alat1, alat2, 0.0, &
                KLEVEL=160, KPARA=91, DMISS=dms, prec=0.01)
           
           do k=1,npout
              call grb2write(mtoutptb,idate,wbp(1,1,k),imx,jmx, &
                   alon1, alon2, alat1, alat2,  float(k), &
                   KLEVEL=160, KPARA=1, DMISS=dms, prec=0.001)
              call grb2write(mtoutip,idate,wbpi(1,1,k),imx,jmx, &
                   alon1, alon2, alat1, alat2,  float(k), &
                   KLEVEL=160, KPARA=191, DMISS=dms, prec=0.01)
           end do
           
#else
           if (m .eq. 1) then
              if (mod(iyr,2) .eq. 0) then
                 mtout = mtoutb
                 mtoutptb = mtoutptbb
                 mtouti = mtoutib
                 mtoutip = mtoutipb                                                   
              else
                 mtout = mtouta
                 mtoutptb = mtoutptba
                 mtouti = mtoutia
                 mtoutip = mtoutipa                                                   
              endif
              
              do k=1,kmax
                 write (mtout) (idate(i),i=1,3), ((wbt(i,j,k),i=1,imx),j=1,jmx)
              end do
              
              do k=1,kmax
                 write (mtout) (idate(i),i=1,3), ((wbs(i,j,k),i=1,imx),j=1,jmx)
              end do
              
              write (mtouti) (idate(i),i=1,3), wbi
              
              do k=1,npout
                 write (mtoutptb) (idate(i),i=1,3), ((wbp(i,j,k),i=1,imx),j=1,jmx)
                 write (mtoutip) (idate(i),i=1,3), ((wbpi(i,j,k),i=1,imx),j=1,jmx)
              end do
              close(mtout)
              close(mtouti)
              close(mtoutptb)
              close(mtoutip)                    
           endif
           if (mod(iyr,2) .eq. 0) then
              mtout = mtouta
              mtoutptb = mtoutptba
              mtouti = mtoutia
              mtoutip = mtoutipa                                   
           else
              mtout = mtoutb
              mtoutptb = mtoutptbb
              mtouti = mtoutib
              mtoutip = mtoutipb                                   
           endif
                      
           do k=1,kmax
              write (mtout) (idate(i),i=1,3), ((wbt(i,j,k),i=1,imx),j=1,jmx)
           end do
           
           do k=1,kmax
              write (mtout) (idate(i),i=1,3), ((wbs(i,j,k),i=1,imx),j=1,jmx)
           end do
           
           write (mtouti) (idate(i),i=1,3), wbi
           
           do k=1,npout
              write (mtoutptb) (idate(i),i=1,3), ((wbp(i,j,k),i=1,imx),j=1,jmx)
              write (mtoutip) (idate(i),i=1,3), ((wbpi(i,j,k),i=1,imx),j=1,jmx)
           end do
#  endif
        endif
     end do
     call grbclose(mtsst)
     call grbclose(mtptb)    
     ! ! ------------- read anomaly data & convert to Potential temperature------------- ! !    
     ! ! ------------- create 2017 data ------------- ! !
  enddo

end program ocnobs_tsq_past_bias

