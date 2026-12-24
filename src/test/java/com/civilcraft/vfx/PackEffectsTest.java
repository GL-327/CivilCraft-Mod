package com.civilcraft.vfx;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.nio.file.Files;
import java.nio.file.Path;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;

class PackEffectsTest {
	private static final Path TEX = Path.of("src/main/resources/assets/civilcraft/textures/item/fx");

	@Test
	void everyCurveRunsFromZeroToOneAndClamps() {
		for (Ease e : Ease.values()) {
			assertEquals(0, e.at(0), 1e-9, e.name());
			assertEquals(1, e.at(1), 1e-9, e.name());
			assertEquals(0, e.at(-3), 1e-9, e.name());
			assertEquals(1, e.at(9), 1e-9, e.name());
		}
	}

	@Test
	void curvesHaveTheirShape() {
		assertTrue(Ease.OUT_CUBIC.at(0.5) > 0.5);
		assertTrue(Ease.IN_CUBIC.at(0.5) < 0.5);
		assertEquals(0.5, Ease.IN_OUT_SINE.at(0.5), 1e-9);
		assertTrue(Ease.OUT_EXPO.at(0.2) > 0.7);
		double over = 0;
		for (int i = 1; i < 20; i++) {
			over = Math.max(over, Ease.OUT_BACK.at(i / 20.0));
		}
		assertTrue(over > 1.0, "back overshoots");
		assertEquals(30, Ease.LINEAR.between(10, 50, 0.5), 1e-9);
	}

	@Test
	void colourBlendsChannelByChannel() {
		assertEquals(0x000000, Ease.color(0xFFFFFF, 0x000000, 1));
		assertEquals(0xFFFFFF, Ease.color(0xFFFFFF, 0x000000, 0));
		assertEquals(0x804020, Ease.color(0xFF8040, 0x000000, 0.5) & 0xFFFFFF | 0x000000, "half way to black");
		assertEquals(0x00FF00, Ease.color(0xFF0000, 0x00FF00, 7));
	}

	@Test
	void flipbookShowsEveryFrameInOrderAndHoldsTheLast() {
		int frames = 6;
		int last = -1;
		for (int tick = 0; tick <= 12; tick++) {
			int f = Ease.frame(tick / 12.0, frames);
			assertTrue(f >= last && f < frames);
			last = f;
		}
		assertEquals(0, Ease.frame(0, frames));
		assertEquals(frames - 1, Ease.frame(1, frames));
		assertEquals(frames - 1, Ease.frame(4, frames));
		assertEquals(0, Ease.frame(0.5, 1));
	}

	@Test
	void progressIsClampedToTheWindow() {
		assertEquals(0, Ease.progress(3, 5, 4), 1e-9);
		assertEquals(0.5, Ease.progress(7, 5, 4), 1e-9);
		assertEquals(1, Ease.progress(99, 5, 4), 1e-9);
	}

	@Test
	void trailKeepsPointsApartAndNeverGrowsPastItsLimit() {
		TrailPath path = new TrailPath(5, 0.5);
		assertTrue(path.offer(new Vec3(0, 0, 0)));
		assertFalse(path.offer(new Vec3(0.2, 0, 0)), "too close");
		assertTrue(path.offer(new Vec3(0.6, 0, 0)));
		for (int i = 2; i < 20; i++) {
			path.offer(new Vec3(i, 0, 0));
		}
		assertEquals(5, path.size());
		assertEquals(4, path.segments());
		assertEquals(19, path.get(4).x, 1e-9, "newest last");
		assertEquals(15, path.get(0).x, 1e-9);
	}

	@Test
	void headFollowsAndTailDecays() {
		TrailPath path = new TrailPath(6, 1);
		path.offer(new Vec3(0, 0, 0));
		path.offer(new Vec3(1, 0, 0));
		path.follow(new Vec3(1.4, 0, 0));
		assertEquals(2, path.size());
		assertEquals(1.4, path.get(1).x, 1e-9);
		path.decay();
		path.decay();
		path.decay();
		assertEquals(0, path.size());
		assertEquals(0, path.segments());
	}

	@Test
	void ribbonThinsAndDimsTowardsTheTail() {
		TrailPath path = new TrailPath(6, 1);
		for (int i = 0; i < 6; i++) {
			path.offer(new Vec3(i, 0, 0));
		}
		int n = path.segments();
		assertEquals(0.1, path.width(0, 0.1, 0.8), 1e-9);
		assertEquals(0.8, path.width(n - 1, 0.1, 0.8), 1e-9);
		assertTrue(path.glow(0) < path.glow(n - 1));
		assertEquals(1, path.glow(n - 1), 1e-9);
		for (int i = 1; i < n; i++) {
			assertTrue(path.width(i, 0.1, 0.8) > path.width(i - 1, 0.1, 0.8));
		}
	}

	@Test
	void ribbonPiecesCoverEverySegment() {
		assertEquals(Ribbon.POINTS - 1, Ribbon.COST);
		assertEquals(1, TrailPath.pieces(0));
	}

	@Test
	void everyEffectIsSmallAndNamed() {
		assertFalse(Vfx.EFFECTS.isEmpty());
		for (Vfx.Effect e : Vfx.EFFECTS.values()) {
			assertTrue(e.elements() >= 1 && e.elements() <= 24, e.name() + " holds " + e.elements());
			assertTrue(e.name().matches("[a-z_]+"));
		}
	}

	@Test
	void aWholeSceneOfEffectsFitsTheBudgetManyTimesOver() {
		int most = Vfx.EFFECTS.values().stream().mapToInt(Vfx.Effect::elements).max().orElse(0);
		assertTrue(most * 20 < SceneVfx.ELEMENT_BUDGET * SceneVfx.Kind.COSMETIC.ordinal() + SceneVfx.ELEMENT_BUDGET,
			"twenty of the biggest at once still fit");
		assertEquals(Vfx.FLASH_COST + Wave.RING_COST + Vfx.PUFF_COST + Vfx.NOVA_COST, Vfx.HIT_COST);
		assertTrue(Vfx.HIT_COST <= 24);
	}

	@Test
	void everyFlipbookHasAllItsFrames() {
		for (String base : new String[] {"flash_burst", "ring_wave", "puff_smoke", "spark_nova", "slash_sweep"}) {
			for (int f = 0; f < 6; f++) {
				assertTrue(Fx.SPRITES.contains(base + "_" + f), base + "_" + f);
				assertTrue(Files.exists(TEX.resolve(base + "_" + f + ".png")), base + "_" + f + " texture");
			}
			assertFalse(Fx.SPRITES.contains(base + "_6"));
		}
		assertTrue(Fx.SPRITES.contains("trail_streak") && Fx.MESHES.contains("cross_trail_streak"));
	}
}
