! program vfillf2py
  
!   ! ! cd $HOME/anl_esm/anlpy/tsec/fsrc/  
!   ! ! ifort vfill2py.F90 -I/data25/theme-C/asteroid/include -L/data25/theme-C/asteroid/lib -lgrib -lftool -L/usr/lib64 -lnetcdff  


subroutine test(im, jm)
  implicit none
  integer, intent(in) :: im, jm

  write(6,*) im, jm
  
end subroutine test

subroutine test2(var)
  implicit none
  real(4), intent(in) :: var(180,360)

  write(6,*) var(121:150,181)
  
end subroutine test2

subroutine test3(im, jm, var)
  implicit none
  integer, intent(in) :: im, jm
  ! real(4), intent(in) :: var(180,360)
  ! real(4), intent(in) :: var(jm,360)
  ! real(4), intent(in) :: var(180,im)
  real(4), intent(in) :: var(jm,im)
  ! real(4), dimension(jm,im), intent(in) :: var
  ! real(4), dimension(180,360), intent(in) :: var

  write(6,*) im, jm
  write(6,*) var(121:150,181)
  
end subroutine test3

subroutine vfill2woa1x1f2py(var0, lon, lat, msk, dms, var)
  implicit none
  integer, parameter :: im = 360, jm = 180
  real(4), intent(in):: dms
  real(4), intent(in):: lon(im), lat(jm)
  integer, intent(in):: msk(im,jm)
  ! real(4), intent(inout)::  var(im,jm)
  ! real(4), intent(in)::  var(im,jm
  real(4), intent(in)::  var0(im,jm)
  real(4), intent(out)::  var(im,jm)
  real(4)::  ww(im,jm)
  integer:: i, j
  integer:: iflg


  var = var0
  do j=1,jm
     do i=1,im
        if (abs(var(i,j)) > 0.1*dms) var(i,j) = dms
     end do
  end do
  call vfill2(var,lon,lat,msk,ww,im,jm,dms,1,iflg)

  write(6,*) im, jm
  write(6,*) var(181,:)

end subroutine vfill2woa1x1f2py



subroutine vfill2f2py(im, jm, var, lon, lat, msk, dms)
  implicit none
  integer, intent(in) :: im, jm
  real(4), intent(in):: dms
  real(4), intent(in):: lon(im), lat(jm)
  integer, intent(in):: msk(im,jm)
  ! real(4), intent(inout)::  var(im,jm)
  real(4), dimension(im, jm), intent(in)::  var(im,jm)
  real(4)::  ww(im,jm)
  integer:: i, j
  integer:: iflg

  ! do j=1,jm
  !    do i=1,im
  !       if (abs(var(i,j)) > 0.1*dms) var(i,j) = dms
  !    end do
  ! end do
  ! call vfill2(var,lon,lat,msk,ww,im,jm,dms,1,iflg)

end subroutine vfill2f2py


