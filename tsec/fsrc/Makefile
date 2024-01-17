
# FC = ifort
include ../../machine/macros.make
# targets := grboutts grbsi grbptb 
targets := grboutts grboutsi grboutptb vfill4 clmboost4

all: $(targets)

clean:
	rm -f *.exe *~

# # FFLAGS = -I/data25/theme-C/asteroid/include -L/data25/theme-C/asteroid/lib -lgrib -lftool -L/usr/lib64 -lnetcdff
# FFLAGS = -I/data38/theme-C/usijimay/config/data25/asteroid/include -L/data38/theme-C/usijimay/config/data25/asteroid/lib -lgrib -lftool -L/usr/lib64 -lnetcdff


# .SUFFIXES:
# .SUFFIXES: .F .F90 .o

grboutts : grboutts.F90
	${FC} grboutts.F90 ${FFLAGS} -o grboutts.exe

grboutsi : grboutsi.F90
	${FC} grboutsi.F90 ${FFLAGS} -o grboutsi.exe

grboutptb : grboutptb.F90
	${FC} grboutptb.F90 ${FFLAGS} -o grboutptb.exe

vfill4 : vfill4.F90
	${FC} vfill4.F90 ${FFLAGS} -o vfill4.exe

clmboost4 : clmboost4.F90
	${FC} clmboost4.F90 ${FFLAGS} -o clmboost4.exe

