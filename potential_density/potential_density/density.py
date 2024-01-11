import numpy as np

class Density:
    def __init__(self):
        self.dc_a = np.array([-0.157406e0, 6.793952e-2, -9.095290e-3, \
                              1.001685e-4, -1.120083e-6, 6.536332e-9 ])

        self.dc_b = np.array([ 0.824493e0, -4.0899e-3, 7.6438e-5, \
                               -8.2467e-7, 5.3875e-9 ])
        self.dc_c = np.array([-5.72466e-3, 1.0227e-4, -1.6546e-6 ])
        self.dc_d = 4.8314e-4
        self.dc_e = np.array([19659.35e0, 144.5863e0, -1.722523e0, \
                            1.019238e-2, -4.768276e-5 ])
        self.dc_f = np.array([52.85624e0, -3.128126e-1, 6.456036e-3, \
                            -5.370396e-5, 3.884013e-1, 9.116446e-3, -4.628163e-4 ])
        self.dc_g = np.array([3.185918e0, 2.189412e-2, -2.823685e-4, 1.715739e-6, \
                            6.703377e-3, -1.839953e-4, 1.912264e-7, 1.477291e-4 ])
        self.dc_h = np.array([2.111102e-4, -1.196438e-5, 1.364330e-7, \
                            -2.048755e-6, 6.375979e-8, 5.240967e-10 ])

        # unit_bar = 1.e-6  # dyn/cm^2 -> bar への変換係数

    def dens(self, t, s, dp, ERR = -9.99e33):
        """
        温位と塩分から密度を求める。
        """
        
        # # Pa to bar
        dp = dp * 1.e-5

        eml1 = self.dc_e[0] + dp*(self.dc_g[0]+dp*self.dc_h[0])
        eml2 = self.dc_e[1] + dp*(self.dc_g[1]+dp*self.dc_h[1])
        eml3 = self.dc_e[2] + dp*(self.dc_g[2]+dp*self.dc_h[2])
        eml4 = self.dc_e[3] + dp*self.dc_g[3]
        eml5 = self.dc_e[4] 

        fml1 = self.dc_f[0] + dp*(self.dc_g[4]+dp*self.dc_h[3])
        fml2 = self.dc_f[1] + dp*(self.dc_g[5]+dp*self.dc_h[4])
        fml3 = self.dc_f[2] + dp*(self.dc_g[6]+dp*self.dc_h[5])
        fml4 = self.dc_f[3] 
        fml5 = self.dc_f[4] + dp*self.dc_g[7]
        fml6 = self.dc_f[5] 
        fml7 = self.dc_f[6] 

        t1 = t
        t2 = t1 * t
        t3 = t2 * t
        t4 = t3 * t
        t5 = t4 * t

        s1 = s
        s05 = np.sqrt(np.abs(s))
        
        l1 = self.dc_a[0] + self.dc_a[1]*t1 + self.dc_a[2]*t2 + self.dc_a[3]*t3 + self.dc_a[4]*t4 + self.dc_a[5]*t5 \
             + s1*(self.dc_b[0]+self.dc_b[1]*t1+self.dc_b[2]*t2+self.dc_b[3]*t3+self.dc_b[4]*t4 \
                   +s05*(self.dc_c[0]+self.dc_c[1]*t1+self.dc_c[2]*t2)+s1*self.dc_d)

        l2 = eml1 + eml2*t1 + eml3*t2 + eml4*t3 + eml5*t4 \
             + s1*(fml1+fml2*t1+fml3*t2+fml4*t3 \
                   +s05*(fml5+fml6*t1+fml7*t2))

        # rho_local = (dp+1.e-3*l1*l2)/(l2-dp)
        rho_local = (1.e3*dp+l1*l2)/(l2-dp)
        # rho_local = (1.e3*l2+l1*l2)/(l2-dp)

        # if(ERR < 0):
        #     ijk_ERR = np.where((t<0.9*ERR) or (s<0.9*ERR) or (dp<0.9*ERR))
        # elif(ERR > 0):
        #     ijk_ERR = np.where((t>0.9*ERR) or (s>0.9*ERR) or (dp>0.9*ERR))
        # else:
        #     ijk_ERR = np.where((t==ERR) or (s==ERR) or (dp==ERR))            

        # rho_local[ijk_ERR] = ERR

        if(np.size(np.shape(rho_local)) > 0):
            if(ERR < 0):
                if(np.any(t<0.9*ERR) or np.any(s<0.9*ERR)):
                    ijk_ERR = np.where((t<0.9*ERR) | (s<0.9*ERR))
                    rho_local[ijk_ERR] = ERR
            elif(ERR > 0):
                if(np.any(t>0.9*ERR) or np.any(s>0.9*ERR)):
                    ijk_ERR = np.where((t>0.9*ERR) | (s>0.9*ERR))
                    rho_local[ijk_ERR] = ERR
            else:
                if(np.any(t==ERR) or np.any(s==ERR)):
                    ijk_ERR = np.where((t==ERR) | (s==ERR))      
                    rho_local[ijk_ERR] = ERR


        return rho_local


    def sigma0(self, t, s, ERR=-9.99e33):
        """
        温位と塩分から海面を基準圧力(基準圧力: 0)としたpotential密度を求める。
        """

        # t1 = np.zeros_like(t)
        # t2 = np.zeros_like(t)
        # t3 = np.zeros_like(t)
        # t4 = np.zeros_like(t)
        # t5 = np.zeros_like(t)
        # t1[t.mask==False] = t[t.mask==False]
        # t2[t.mask==False] = t1[t.mask==False] * t[t.mask==False]
        # t3[t.mask==False] = t2[t.mask==False] * t[t.mask==False]
        # t4[t.mask==False] = t3[t.mask==False] * t[t.mask==False]
        # t5[t.mask==False] = t4[t.mask==False] * t[t.mask==False]
        
        t1 = t
        t2 = t1 * t
        t3 = t2 * t
        t4 = t3 * t
        t5 = t4 * t


        s1 = s
        s05 = np.sqrt(np.abs(s))

        sigma = self.dc_a[0] + self.dc_a[1]*t1 + self.dc_a[2]*t2 + self.dc_a[3]*t3 + self.dc_a[4]*t4 + self.dc_a[5]*t5 \
                + s1*(self.dc_b[0]+self.dc_b[1]*t1+self.dc_b[2]*t2+self.dc_b[3]*t3+self.dc_b[4]*t4 \
                      +s05*(self.dc_c[0]+self.dc_c[1]*t1+self.dc_c[2]*t2)+s1*self.dc_d)

        # if(np.size(np.shape(sigma)) > 0):
        #     if(('_mask' in t.__dict__.keys()) or ('_mask' in s.__dict__.keys())):
        #         if(np.any(t.mask == True) or np.any(s.mask == True)):
        #             ijk_ERR = np.where((t.mask==True) | (s.mask==True) > 0)
        #             if('_fill_value' in t.__dict__.keys()):
        #                 sigma[ijk_ERR] = t.fill_value
        #                 sigma.mask[ijk_ERR] = True
        #                 sigma.fill_value = t.fill_value
        #             elif('_fill_value' in t.__dict__.keys()):
        #                 sigma[ijk_ERR] = s.fill_value  
        #                 sigma.mask[ijk_ERR] = True
        #                 sigma.fill_value = s.fill_value     
        #             else:
        #                 sigma[ijk_ERR] = ERR                        
        #                 sigma.mask[ijk_ERR] = True
        #                 sigma.fill_value = ERR  

        #     if(ERR < 0):
        #         if(np.any(t<0.9*ERR) or np.any(s<0.9*ERR)):
        #             ijk_ERR = np.where((t<0.9*ERR) | (s<0.9*ERR))
        #             sigma[ijk_ERR] = ERR
        #     elif(ERR > 0):
        #         if(np.any(t>0.9*ERR) or np.any(s>0.9*ERR)):
        #             ijk_ERR = np.where((t>0.9*ERR) | (s>0.9*ERR))
        #             sigma[ijk_ERR] = ERR
        #     else:
        #         if(np.any(t==ERR) or np.any(s==ERR)):
        #             ijk_ERR = np.where((t==ERR) | (s==ERR))      
        #             sigma[ijk_ERR] = ERR


        return sigma
    
