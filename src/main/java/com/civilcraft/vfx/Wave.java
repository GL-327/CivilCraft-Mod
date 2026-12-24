package com.civilcraft.vfx;

import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.Vec3;

/** Rings and domes that grow fast, slow down and fade: the shape of anything that spreads from a point. */
public final class Wave {
	public static final int RING_COST = 2;
	public static final int DOME_COST = 3;
	private static final double GROUND = 0.06;

	private Wave() {
	}

	/** Two flat rings on the ground, the second trailing the first, that expand to {@code radius}. */
	public static Scene ring(ServerLevel level, Vec3 pos, double radius, int rgb, int ticks) {
		int t = Math.max(6, ticks);
		float d = (float) (radius * 2);
		Scene sc = Scene.at(level, pos).budget(SceneVfx.Kind.COSMETIC, RING_COST).javaOnly();
		Vec3 up = new Vec3(0, GROUND, 0);
		Flipbook.attach(sc, up, Flipbook.Spec.of("ring_wave", 6, t, d * 0.25f, d, rgb).flat().ease(Ease.OUT_CUBIC));
		Flipbook.attach(sc, up.add(0, 0.01, 0), Flipbook.Spec.of("ring_wave", 6, t, d * 0.1f, d * 0.8f, FxMath.lighten(rgb, 0.45)).flat().ease(Ease.OUT_EXPO));
		ringFallback(sc, level, pos, radius, rgb, t);
		return sc.lifetime(t + 2).start();
	}

	/** A hemisphere of hex cells that snaps up to {@code radius} over a ring, shivers and fades. */
	public static Scene dome(ServerLevel level, Vec3 pos, double radius, int rgb, int ticks) {
		int t = Math.max(10, ticks);
		float d = (float) (radius * 2);
		Scene sc = Scene.at(level, pos).budget(SceneVfx.Kind.COSMETIC, DOME_COST).javaOnly();
		ItemDisplayElement hex = sc.add(Displays.fullBright(Displays.item(Fx.stack("dome_hex_cell", rgb), hemi(0.01f))));
		Flipbook.attach(sc, new Vec3(0, GROUND, 0), Flipbook.Spec.of("ring_wave", 6, Math.min(t, 12), d * 0.4f, d * 1.05f, FxMath.lighten(rgb, 0.4)).flat().ease(Ease.OUT_EXPO));
		Flipbook.attach(sc, new Vec3(0, GROUND + 0.01, 0), Flipbook.Spec.of("ring_wave", 6, Math.min(t, 18), d * 0.2f, d, rgb).flat().ease(Ease.OUT_CUBIC));
		int[] shown = {-1};
		sc.every(1, () -> {
			int age = sc.age();
			double grow = Ease.OUT_EXPO.at(age / 5.0);
			double leave = Ease.progress(age, t - 6, 6);
			float k = (float) (grow * (1 - Ease.IN_CUBIC.at(leave)) * FxMath.pulse(age, 14, 1.0, 1.03));
			sc.tween(hex, hemi(Math.max(0.01f, d * k)), 1);
			int tint = Ease.color(rgb, 0, Ease.IN_QUAD.at((age - t * 0.5) / (t * 0.5)));
			if (tint != shown[0] && age % 3 == 0) {
				hex.setItem(Fx.stack("dome_hex_cell", tint));
				shown[0] = tint;
			}
		});
		ringFallback(sc, level, pos, radius, rgb, t);
		sc.at(3, () -> Viewers.sphere(level, pos, radius, ParticleTypes.END_ROD, 14));
		return sc.lifetime(t + 2).start();
	}

	private static void ringFallback(Scene sc, ServerLevel level, Vec3 pos, double radius, int rgb, int t) {
		var dust = Viewers.dust(rgb, 1.2f);
		int points = (int) Math.max(10, Math.min(48, radius * 7));
		Vec3 low = pos.add(0, 0.15, 0);
		for (int i = 1; i <= 3; i++) {
			double k = Ease.OUT_CUBIC.at(i / 3.0);
			sc.at(Math.max(1, i * t / 6), () -> Viewers.ring(level, low, radius * k, dust, points));
		}
	}

	/** The dome model is a tall ogive 16 high; half the scale in y makes a hemisphere whose base sits on the ground. */
	private static Xf hemi(float diameter) {
		return Xf.at(0, diameter / 4 + GROUND, 0).scale(diameter, diameter / 2, diameter);
	}
}
