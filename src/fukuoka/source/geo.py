"""JGD2011 緯度経度 → 平面直角座標系 第2系(EPSG:6670) → マイクラ座標。
国土地理院の計算式(Kawase 2011)と同じガウス・クリューゲル投影。標準ライブラリのみ。"""
import math
A, F, M0 = 6378137.0, 1 / 298.257222101, 0.9999
LAT0, LON0 = math.radians(33.0), math.radians(131.0)      # 第2系の原点
SOUTH, NORTH, WEST, EAST = 33.5810, 33.5965, 130.3715, 130.4240
n = F / (2 - F)
_a = [0, n/2 - 2*n**2/3 + 5*n**3/16 + 41*n**4/180, 13*n**2/48 - 3*n**3/5 + 557*n**4/1440, 61*n**3/240 - 103*n**4/140, 49561*n**4/161280]
_A = [1 + n**2/4 + n**4/64, -1.5*(n - n**3/8), 15/16*(n**2 - n**4/4), -35/48*n**3, 315/512*n**4]
_R = M0 * A / (1 + n)
_S0 = _R * (_A[0]*LAT0 + sum(_A[j]*math.sin(2*j*LAT0) for j in range(1, 5)))
_K = _R * _A[0]
_c = 2*math.sqrt(n)/(1 + n)

def to_plane(lat, lon):
    """(北向きX[m], 東向きY[m])。測量の座標なのでXが北"""
    p, l = math.radians(lat), math.radians(lon) - LON0
    t = math.sinh(math.atanh(math.sin(p)) - _c*math.atanh(_c*math.sin(p)))
    xi, eta = math.atan2(t, math.cos(l)), math.atanh(math.sin(l)/math.sqrt(1 + t*t))
    x = _K*(xi + sum(_a[j]*math.sin(2*j*xi)*math.cosh(2*j*eta) for j in range(1, 5))) - _S0
    y = _K*(eta + sum(_a[j]*math.cos(2*j*xi)*math.sinh(2*j*eta) for j in range(1, 5)))
    return x, y

NW = to_plane(NORTH, WEST)
def to_mc(lat, lon):
    """北西の角を原点に、東を+X、南を+Z にする"""
    x, y = to_plane(lat, lon)
    return y - NW[1], NW[0] - x
if __name__ == '__main__':
    print('原点の平面直角座標 X(北)=%.3f Y(東)=%.3f' % NW)
    for k, a in dict(NW=(NORTH, WEST), NE=(NORTH, EAST), SW=(SOUTH, WEST), SE=(SOUTH, EAST)).items(): print(k, '%.2f %.2f' % to_mc(*a))
