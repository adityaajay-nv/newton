# SPDX-FileCopyrightText: Copyright (c) 2026 The Newton Developers
# SPDX-License-Identifier: Apache-2.0

import unittest

import numpy as np

import newton
from newton.tests.unittest_utils import USD_AVAILABLE


@unittest.skipUnless(USD_AVAILABLE, "Requires usd-core")
class TestImportUsdDisplayColor(unittest.TestCase):
    def test_unmaterialed_visual_colors(self):
        """Use neutral gray by default and preserve authored USD display color."""
        from pxr import Usd, UsdGeom, UsdPhysics

        stage = Usd.Stage.CreateInMemory()
        UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
        UsdGeom.SetStageMetersPerUnit(stage, 1.0)
        UsdPhysics.Scene.Define(stage, "/physicsScene")

        body = UsdGeom.Xform.Define(stage, "/Body")
        UsdPhysics.RigidBodyAPI.Apply(body.GetPrim())

        UsdGeom.Cube.Define(stage, "/Body/Unmaterialed")
        authored = UsdGeom.Cube.Define(stage, "/Body/Authored")
        authored.CreateDisplayColorAttr([(0.1, 0.2, 0.3)])

        builder = newton.ModelBuilder()
        result = builder.add_usd(stage)

        unmaterialed = result["path_shape_map"]["/Body/Unmaterialed"]
        authored = result["path_shape_map"]["/Body/Authored"]
        expected_neutral = newton.utils.color_linear_to_srgb((0.18, 0.18, 0.18))
        expected_authored = newton.utils.color_linear_to_srgb((0.1, 0.2, 0.3))

        np.testing.assert_allclose(builder.shape_color[unmaterialed], expected_neutral, atol=1.0e-6, rtol=1.0e-6)
        np.testing.assert_allclose(builder.shape_color[authored], expected_authored, atol=1.0e-6, rtol=1.0e-6)


if __name__ == "__main__":
    unittest.main(verbosity=2)
