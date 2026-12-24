package com.civilcraft.vfx;

import java.util.LinkedHashMap;
import java.util.Map;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

/**
 * The effects gameplay code calls, built from pack art on item displays. Each one is a few elements inside the cosmetic budget, is
 * hidden from Bedrock players and gives them a vanilla particle version instead. Colours are 0xRRGGBB; positions are world.
 */
public final class Vfx {
	public static final int FLASH_COST = 2;
	public static final int NOVA_COST = 3;
	public static final int PUFF_COST = 1;
	public static final int SLASH_COST = 2;
	public static final int HIT_COST = FLASH_COST + Wave.RING_COST + PUFF_COST + NOVA_COST;

	/** Plays a preview of one effect at a spot for the person who asked. */
	@FunctionalInterface
	interface Play {
		void at(ServerLevel level, Vec3 pos, ServerPlayer who);
	}

	/** A named effect and the most elements it can hold at once. */
	record Effect(String name, int elements, Play play) {
	}

	static final Map<String, Effect> EFFECTS = new LinkedHashMap<>();

	static {
		int blue = 0x55B8FF;
		int gold = 0xFFC23A;
		int red = 0xFF4A3A;
		int violet = 0xB06CFF;
		def("flash", FLASH_COST, (l, p, w) -> flash(l, p.add(0, 1.5, 0), 2.4, gold));
		def("glow", Glow.COST, (l, p, w) -> Glow.pulse(l, p.add(0, 1.5, 0), 0.8, blue, 60));
		def("wave", Wave.RING_COST, (l, p, w) -> Wave.ring(l, p, 5, red, 18));
		def("dome", Wave.DOME_COST, (l, p, w) -> Wave.dome(l, p, 4, violet, 80));
		def("nova", NOVA_COST, (l, p, w) -> nova(l, p.add(0, 1.5, 0), 2.2, gold));
		def("puff", PUFF_COST, (l, p, w) -> puff(l, p.add(0, 0.4, 0), 1.6, 0x9AA3B0));
		def("slash", SLASH_COST, (l, p, w) -> slash(l, w.getEyePosition(), w.getYRot(), -20, 3.6, blue));
		def("hit", HIT_COST, (l, p, w) -> hit(l, p, 1.4, red));
		def("ribbon", Ribbon.COST, (l, p, w) -> Ribbon.follow(w, violet, 0.7, 120));
	}

	private Vfx() {
	}

	private static void def(String name, int elements, Play play) {
		EFFECTS.put(name, new Effect(name, elements, play));
	}

	/** A star shaped flash that faces the viewer, with a wide bloom behind it. {@code size} is its width in blocks. */
	public static Scene flash(ServerLevel level, Vec3 pos, double size, int rgb) {
		Scene sc = Scene.at(level, pos).budget(SceneVfx.Kind.COSMETIC, FLASH_COST).javaOnly();
		float s = (float) size;
		Flipbook.attach(sc, Vec3.ZERO, Flipbook.Spec.of("flash_burst", 6, 7, s * 0.5f, s, FxMath.lighten(rgb, 0.6)).ease(Ease.OUT_EXPO).spin(35));
		Flipbook.attach(sc, Vec3.ZERO, Flipbook.Spec.of("glow_wide", 1, 9, s * 1.6f, s * 0.2f, rgb).ease(Ease.OUT_QUAD));
		sc.at(1, () -> {
			Viewers.particle(level, pos, ParticleTypes.END_ROD, (int) Math.max(4, size * 5), size * 0.2, size * 0.2, size * 0.2, 0.08);
			Viewers.particle(level, pos, Viewers.dust(rgb, (float) Math.max(1, size * 0.6)), (int) Math.max(3, size * 3), size * 0.25, size * 0.25, size * 0.25, 0);
		});
		return sc.lifetime(10).start();
	}

	/** Sparks thrown out in every direction from a point, three layers turned against each other. */
	public static Scene nova(ServerLevel level, Vec3 pos, double radius, int rgb) {
		Scene sc = Scene.at(level, pos).budget(SceneVfx.Kind.COSMETIC, NOVA_COST).javaOnly();
		float d = (float) (radius * 2);
		for (int i = 0; i < 3; i++) {
			Flipbook.attach(sc, Vec3.ZERO, Flipbook.Spec.of("spark_nova", 6, 9 + i, d * (0.5f + 0.25f * i), d * (0.9f + 0.2f * i), i == 1 ? FxMath.lighten(rgb, 0.4) : rgb)
				.ease(Ease.OUT_CUBIC).spin(i == 1 ? 60 : -45 + i * 30));
		}
		sc.at(1, () -> {
			Viewers.sphere(level, pos, radius * 0.6, ParticleTypes.END_ROD, 10);
			Viewers.particle(level, pos, Viewers.dust(rgb, 1.1f), 8, radius * 0.4, radius * 0.4, radius * 0.4, 0);
		});
		return sc.lifetime(13).start();
	}

	/** A puff of smoke or dust that billows, rises a little and breaks up. */
	public static Scene puff(ServerLevel level, Vec3 pos, double size, int rgb) {
		Scene sc = Scene.at(level, pos).budget(SceneVfx.Kind.COSMETIC, PUFF_COST).javaOnly();
		float s = (float) size;
		Flipbook.attach(sc, Vec3.ZERO, Flipbook.Spec.of("puff_smoke", 6, 14, s * 0.4f, s, rgb)
			.ease(Ease.OUT_CUBIC).fadeTo(Ease.color(rgb, 0, 0.7)).pose((t, sz) -> Xf.at(0, 0.5 * Ease.OUT_QUAD.at(t), 0).rotZ((float) (20 * t)).scale(sz)));
		sc.at(1, () -> Viewers.particle(level, pos, ParticleTypes.CLOUD, (int) Math.max(3, size * 4), size * 0.3, size * 0.2, size * 0.3, 0.02));
		return sc.lifetime(16).start();
	}

	/**
	 * A crescent that sweeps across in front of {@code yaw} (degrees, as {@code entity.getYRot()}), rolled by {@code roll} degrees,
	 * with a thin hot edge on top. {@code size} is its width in blocks.
	 */
	public static Scene slash(ServerLevel level, Vec3 pos, float yaw, float roll, double size, int rgb) {
		Scene sc = Scene.at(level, pos).budget(SceneVfx.Kind.COSMETIC, SLASH_COST).javaOnly();
		Vec3 forward = new Vec3(-Math.sin(Math.toRadians(yaw)) * size * 0.55, 0, Math.cos(Math.toRadians(yaw)) * size * 0.55);
		Flipbook.Pose swing = (t, sz) -> Xf.at(forward).rotY(-yaw).rotZ((float) (roll - 40 * (1 - Ease.OUT_EXPO.at(t)))).scale(sz, sz, 1);
		Flipbook.attach(sc, Vec3.ZERO, Flipbook.Spec.of("slash_sweep", 6, 8, (float) size * 0.8f, (float) size, rgb).ease(Ease.OUT_CUBIC).pose(swing));
		Flipbook.attach(sc, Vec3.ZERO, Flipbook.Spec.of("slash_sweep", 6, 7, (float) size * 0.76f, (float) size * 0.96f, FxMath.lighten(rgb, 0.75)).ease(Ease.OUT_CUBIC).pose(swing));
		sc.at(1, () -> {
			Vec3 side = new Vec3(Math.cos(Math.toRadians(yaw)), 0, Math.sin(Math.toRadians(yaw))).scale(size * 0.5);
			Viewers.line(level, pos.add(forward).subtract(side), pos.add(forward).add(side), ParticleTypes.SWEEP_ATTACK, size * 0.5);
			Viewers.line(level, pos.add(forward).subtract(side), pos.add(forward).add(side), Viewers.dust(rgb, 1.0f), 0.5);
		});
		return sc.lifetime(11).start();
	}

	/** Everything a hit needs: flash, shock ring, smoke and sparks. {@code power} runs from 0.3 (a tap) to 3 (a slam). */
	public static Scene hit(ServerLevel level, Vec3 pos, double power, int rgb) {
		double p = Math.max(0.3, Math.min(3, power));
		Scene flash = flash(level, pos.add(0, 0.6, 0), 1.2 + p, rgb);
		Wave.ring(level, pos, 1.4 + 1.8 * p, rgb, 10 + (int) (4 * p));
		puff(level, pos.add(0, 0.3, 0), 0.8 + 0.6 * p, FxMath.dim(rgb, 0.45));
		nova(level, pos.add(0, 0.5, 0), 0.9 + 0.8 * p, rgb);
		return flash;
	}

	/** A ribbon behind an entity; see {@link Ribbon}. */
	public static Scene trail(Entity entity, int rgb, double width, int ticks) {
		return Ribbon.follow(entity, rgb, width, ticks);
	}
}
