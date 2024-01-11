import numpy as np

class PotTempUNESCO():
    def __init__(self):
        self.a0 =  3.5803e-5
        self.a1 =  8.5258e-6
        self.a2 = -6.8360e-8
        self.a3 =  6.6228e-10

        self.b0 =  1.8932e-6
        self.b1 = -4.2393e-8

        self.c0 =  1.8741e-8
        self.c1 = -6.7795e-10
        self.c2 =  8.7330e-12
        self.c3 = -5.4481e-14

        self.d0 = -1.1351e-10
        self.d1 =  2.7759e-12

        self.e0 = -4.6206e-13
        self.e1 =  1.8676e-14
        self.e2 = -2.1687e-16

    def t2pott(self, t, s, p, p0 = 0., ERR = -9.99e33):
        """
        温度と塩分、圧力から温位を求める。
        """
        
        gamma0 = self.a0 + self.a1*t + self.a2*t*t + self.a3 * t*t*t \
                 + (self.b0 + self.b1*t) * (s - 35.0)

        cds = self.c0 + self.c1*t + self.c2*t*t + self.c3 * t*t*t \
                 + (self.d0 + self.d1*t) * (s - 35.0)

        es = self.e0 + self.e1*t + self.e2*t*t 


        if (np.shape(t) == np.shape(p)) or (np.size(p) == 0):
            gammadp = gamma0 * (p -p0) + 0.5 * cds * (p**2-p0**2) + 0.33333333 * es * (p**3-p0**3)
        elif np.size(np.shape(t)) < 4:
            print('t and s arrays must be (k,...)')
            gammadp = (gamma0.T * (p -p0).T + 0.5 * cds.T * (p-p0).T**2 + 0.33333333 * es.T * (p-p0).T **3).T
        elif (np.size(np.shape(t)) == 4)*(np.size(np.shape(p) == 1)):
            print('t and s arrays must be (n,k,j,i)')
            gammadp = np.transpose((np.transpose(gamma0, (0,2,2,1)) * (p -p0).T + 0.5 * np.transpose(cds, (0,3,2,1)) * (p-p0).T**2 + 0.33333333 * np.transpose(es, (0,3,2,1)) * (p-p0).T **3), (0,3,2,1))            
        
        theta = t - gammadp

        return theta


    def t2pott_4D(self, t, s, p, ndp = 101, p0 = 0., ERR = -9.99e33):
        """
        温度と塩分、圧力から温位を求める。
        """
        # # t: 4D data
        # # s: 4D data
        # # p: 1D data

        
        gamma0 = self.a0 + self.a1*t + self.a2*t*t + self.a3 * t*t*t \
                 + (self.b0 + self.b1*t) * (s - 35.0)

        cds = self.c0 + self.c1*t + self.c2*t*t + self.c3 * t*t*t \
                 + (self.d0 + self.d1*t) * (s - 35.0)

        es = self.e0 + self.e1*t + self.e2*t*t 

        if p == 0:
            theta = t
        else:
            pz = np.linspace(p0, p, ndp)
            dp = np.diff(pz)[0]
            gamma = gamma0 + cds *pz + es *pz*pz
            theta = t - np.sum(gamma * dp)

        return theta

        

