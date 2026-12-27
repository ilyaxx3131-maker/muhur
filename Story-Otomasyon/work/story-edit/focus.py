from junction import *
a,b=get(src[1],[0,6])
d,e=get(src[2],[-7,-1])
f,g=get(src[4],[0,6])
cv.imwrite(str(wd/'details.jpg'),np.hstack([cv.resize(v,(252,448),interpolation=cv.INTER_AREA) for v in [a,e,f]]))
