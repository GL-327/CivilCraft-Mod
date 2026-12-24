package com.civilcraft.vfx;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.Random;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;
import org.joml.Matrix4fc;
import org.joml.Vector3f;
import org.junit.jupiter.api.Test;

class XfTest {
	private static Vector3f apply(Matrix4f m, float x, float y, float z) {
		return m.transformPosition(new Vector3f(x, y, z));
	}

	private static void assertVec(Vector3f v, float x, float y, float z) {
		assertEquals(x, v.x, 1e-4f, "x");
		assertEquals(y, v.y, 1e-4f, "y");
		assertEquals(z, v.z, 1e-4f, "z");
	}

	@Test
	void translationAndScaleApplyInVanillaOrder() {
		Matrix4f m = Xf.at(1, 2, 3).scale(2, 4, 6).matrix();
		assertVec(apply(m, 1, 1, 1), 3, 6, 9);
		assertVec(apply(m, 0, 0, 0), 1, 2, 3);
	}

	@Test
	void pivotKeepsTheBlockMiddleOnTheTranslation() {
		Matrix4f m = Xf.at(10, 20, 30).scale(2, 4, 2).rotY(33).centered().matrix();
		assertVec(apply(m, 0.5f, 0.5f, 0.5f), 10, 20, 30);
	}

	@Test
	void pivotHoldsUnderAnyRotation() {
		Matrix4f m = Xf.at(0, 5, 0).scale(3).rotX(40).rotY(70).rotZ(15).pivot(0.5f, 0, 0.5f).matrix();
		assertVec(apply(m, 0.5f, 0, 0.5f), 0, 5, 0);
	}

	@Test
	void rotYTurnsPlusXTowardsMinusZ() {
		Matrix4f m = Xf.identity().rotY(90).matrix();
		assertVec(apply(m, 1, 0, 0), 0, 0, -1);
	}

	@Test
	void aimPointsPlusZAlongTheDirection() {
		Matrix4f m = Xf.identity().aim(0, 1, 0).matrix();
		assertVec(apply(m, 0, 0, 1), 0, 1, 0);
		Matrix4f diagonal = Xf.at(1, 1, 1).aim(3, 0, 4).scale(1, 1, 5).matrix();
		assertVec(apply(diagonal, 0, 0, 1), 4, 1, 5);
	}

	@Test
	void headingPointsPlusZAlongTheDirectionAndKeepsTheTopUp() {
		for (int turn = 0; turn < 360; turn += 15) {
			Vector3f to = new Vector3f((float) Math.sin(Math.toRadians(turn)), 0.4f, (float) Math.cos(Math.toRadians(turn))).normalize();
			Matrix4f m = Xf.identity().heading(to.x, to.y, to.z).matrix();
			assertVec(apply(m, 0, 0, 1), to.x, to.y, to.z);
			assertEquals(Math.hypot(to.x, to.z), apply(m, 0, 1, 0).y, 1e-4, "its top at " + turn);
			assertEquals(0, apply(m, 1, 0, 0).y, 1e-4, "its side at " + turn);
		}
	}

	@Test
	void stretchedBeamStartsAtItsPivotAndEndsAtTheTarget() {
		Matrix4f m = Xf.at(0, 0, 0).aim(0, 0, 10).scale(0.3f, 0.3f, 10).pivot(0.5f, 0.5f, 0).matrix();
		assertVec(apply(m, 0.5f, 0.5f, 0), 0, 0, 0);
		assertVec(apply(m, 0.5f, 0.5f, 1), 0, 0, 10);
	}

	@Test
	void aimWithZeroLengthKeepsIdentity() {
		Matrix4f m = Xf.identity().aim(0, 0, 0).matrix();
		assertVec(apply(m, 1, 2, 3), 1, 2, 3);
	}

	@Test
	void rotationCallsChainLastAppliedFirst() {
		Matrix4f m = Xf.identity().rotY(90).rotX(90).matrix();
		// X rotation first: +Z becomes -Y... then Y rotation leaves a vertical vector alone.
		assertVec(apply(m, 0, 0, 1), 0, -1, 0);
	}

	/** Long pieces of a wall side by side leave no slit, however slanted they are. */
	@Test
	void laysABlockOverAnyPieceOfAPlane() {
		Random random = new Random(5);
		for (int i = 0; i < 400; i++) {
			Vec3 corner = new Vec3(random.nextDouble() * 400 - 200, random.nextDouble() * 100, random.nextDouble() * 400 - 200);
			Vec3 along = new Vec3(random.nextGaussian(), random.nextGaussian() * 0.2, random.nextGaussian()).normalize().scale(4 + random.nextDouble() * 300);
			Vec3 up = new Vec3(random.nextGaussian(), 1.5, random.nextGaussian()).normalize().scale(3 + random.nextDouble() * 60);
			Matrix4fc laid = Xf.over(corner, along, up).getMatrix();
			for (int n = 0; n < 4; n++) {
				Vec3 want = corner.add(along.scale(n & 1)).add(up.scale(n >> 1));
				Vector3f is = laid.transformPosition(new Vector3f(n & 1, n >> 1, 0));
				assertTrue(want.distanceTo(new Vec3(is.x, is.y, is.z)) < 0.01, "corner " + n + " of " + along + " " + up + " is at " + is + " and not at " + want);
			}
		}
	}
}
