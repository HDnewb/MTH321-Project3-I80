"""Small deterministic checks that need no reference outputs."""
import unittest
import numpy as np
from fv import face_flux, step

METHODS = ('Upwind', 'LF', 'Rusanov', 'LW', 'Godunov', 'MUSCL', 'WENO5')

class TrafficTests(unittest.TestCase):
    def test_entropy_flux(self):
        for pair, exact in [((.15,.65),.1275), ((.8,.2),.25)]:
            flux = face_flux(np.array(pair), 'Godunov', .4, bc=pair)
            self.assertAlmostEqual(flux[1], exact, places=12)

    def test_uniform_open_road(self):
        state = np.full(35, .6)
        for method in METHODS:
            for n in (1,2,4):
                grid = np.repeat(state, n)
                result, _ = step(grid, method, .4, (.6,.6), -.2)
                np.testing.assert_allclose(result, grid, atol=1e-12, rtol=0)

    def test_periodic_mass(self):
        state = .3 + .1*np.sin(2*np.pi*(np.arange(64)+.5)/64)
        for method in METHODS:
            result, _ = step(state, method, .4, a=.4)
            self.assertLess(abs(result.mean()-state.mean()), 1e-12)

    def test_negative_speed(self):
        state = np.array([.1,.3,.5,.2])
        result, _ = step(state,'Upwind',.4,a=-.5)
        np.testing.assert_allclose(result, .8*state+.2*np.roll(state,-1))

    def test_alternating_mode(self):
        state = (-1.)**np.arange(40)
        for c in (.9,1.1):
            result = state.copy()
            for _ in range(14):
                result -= c*(result-np.roll(result,1))
            self.assertAlmostEqual(abs(result[0]),abs(1-2*c)**14,places=10)

if __name__ == '__main__':
    unittest.main(verbosity=2)
