package com.civilcraft.vfx;

import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

/** A light made of three layers, a wide faint bloom, a body and a hot core, that pops in with a little overshoot, breathes and goes out. */
public final class Glow {
	public static final int COST = 3;

	private Glow() {
	}

	public static Scene pulse(ServerLevel level, Vec3 pos, double radius, int rgb, int ticks) {
		Scene sc = Scene.at(level, pos).budget(SceneVfx.Kind.COSMETIC, COST).javaOnly();
		build(sc, Vec3.ZERO, radius, rgb, ticks);
		fallback(sc, level, pos, radius, rgb, ticks);
		return sc.lifetime(Math.max(6, ticks) + 2).start();
	}

	/** A glow that stays at the entity's chest for {@code ticks}. */
	public static Scene follow(Entity entity, double radius, int rgb, int ticks) {
		Scene sc = Scene.on(entity).budget(SceneVfx.Kind.COSMETIC, COST).javaOnly();
		build(sc, new Vec3(0, entity.getBbHeight() * 0.6, 0), radius, rgb, ticks);
		ServerLevel level = (ServerLevel) entity.level();
		sc.every(4, () -> {
			Vec3 at = entity.position().add(0, entity.getBbHeight() * 0.6, 0);
			Viewers.particle(level, at, Viewers.dust(rgb, (float) Math.max(0.8, radius)), 3, radius * 0.3, radius * 0.3, radius * 0.3, 0);
		});
		return sc.lifetime(Math.max(6, ticks) + 2).start();
	}

	private static void build(Scene sc, Vec3 at, double radius, int rgb, int ticks) {
		int t = Math.max(6, ticks);
		float r = (float) radius;
		String[] sprite = {"glow_wide", "orb_soft", "orb_core"};
		float[] size = {r * 3.2f, r * 1.7f, r * 0.7f};
		int[] tint = {Ease.color(rgb, 0, 0.45), rgb, FxMath.lighten(rgb, 0.7)};
		ItemDisplayElement[] layers = new ItemDisplayElement[3];
		for (int i = 0; i < 3; i++) {
			ItemDisplayElement e = Displays.fullBright(Displays.item(Fx.stack(sprite[i], tint[i]), Xf.at(at).scale(0.01f)));
			Displays.billboard(e, Display.BillboardConstraints.CENTER);
			layers[i] = sc.add(e);
		}
		sc.every(1, () -> {
			int age = sc.age();
			double in = Ease.OUT_BACK.at(age / 3.0);
			double out = 1 - Ease.IN_CUBIC.at(Ease.progress(age, t - 4, 4));
			double breathe = FxMath.pulse(age, 10, 0.92, 1.08);
			for (int i = 0; i < 3; i++) {
				float k = (float) (in * out * (i == 0 ? 1 : breathe));
				sc.tween(layers[i], Xf.at(at).scale(Math.max(0.01f, size[i] * k)), 1);
			}
		});
	}

	private static void fallback(Scene sc, ServerLevel level, Vec3 pos, double radius, int rgb, int ticks) {
		sc.at(1, () -> Viewers.particle(level, pos, ParticleTypes.END_ROD, 4, radius * 0.3, radius * 0.3, radius * 0.3, 0.01));
		sc.every(5, () -> Viewers.particle(level, pos, Viewers.dust(rgb, (float) Math.max(0.8, radius)), 4, radius * 0.4, radius * 0.4, radius * 0.4, 0));
	}
}
