import numpy as np
def smooth(a,k): q=np.pad(a,k,'edge'); return np.convolve(q,np.ones(2*k+1)/(2*k+1),'valid')
