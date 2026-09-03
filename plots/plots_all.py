import hist_gmssts
import tostasga_ssps
import ProjFORA_jpnsea
import seaice_base
import cmip_tos_eof_hist
import cmip_thetao_prj
import cmip_sss_prj
import hist_trnds_cmipobs
import hist_inv_cmipobs
import nwm_sstsss
import cmip_tos_eof_ssp
import tosga_time_ssp
import seaice_ant_nwm
import seaice_arc_nwm
import seaice_arc_ssp

dpis = [None, 900]

for dpi in dpis:
    hist_gmssts.main(dpi = dpi, nf = 1)
    tostasga_ssps.main(1850, 2100, dpi = dpi, nf = 2)
    seaice_base.main(dpi = dpi, nf = 3)
    ProjFORA_jpnsea.main(dpi = dpi, nf = 4)    
    cmip_tos_eof_hist.main(dpi = dpi, nf = 5)
    # cmip_thetao_prj.main(dpi = dpi, nf = 7)
    # cmip_sss_prj.main(dpi = dpi, nf = 8)
    # hist_trnds_cmipobs.main(dpi = dpi, nf = 9)
    hist_inv_cmipobs.main(dpi = dpi, nf = 7)
    nwm_sstsss.main(dpi = dpi, nf = 8)
    cmip_tos_eof_ssp.main(dpi = dpi, nf = 9)
    tosga_time_ssp.main(1960, 2100, dpi = dpi, nf = 12)
    seaice_arc_nwm.main(dpi = dpi, nf = 13)
    seaice_ant_nwm.main(dpi = dpi, nf = 14)    
    seaice_arc_ssp.main(dpi = dpi, nf = 15)
