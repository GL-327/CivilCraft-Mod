package com.civilcraft.vfx;

import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.List;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Display;
import net.minecraft.world.phys.Vec3;

/**
 * Three planes of light that run from one end to the other round the same line, with a flare where the beam leaves and a star where it
 * lands. The light is drawn in the beam's own colour, deeper at the edge and nearly white in the middle.
 */
public final class Beam {
	/** {@code thickness} is the width of the bright part in blocks; {@code ticks} is the lifetime of a one-shot beam. */
	public record Options(int colour, float thickness, int ticks, boolean particles) {
		public static final Options DEFAULT = new Options(0xFF5533, 0.35f, 10, true);

		public Options withColour(int c) {
			return new Options(c, thickness, ticks, particles);
		}
	}

	private static final int AIM_TICKS = 3;
	/** The light reaches this many times as wide as the bright part. */
	private static final float GLOW = 4.2f;
	private static final float HEART = 3f;
	/** How far the two wide planes lean from the upright one. */
	private static final double SPREAD = 38;
	private static final float FLARE = 6.5f;
	private static final float STAR = 8.5f;

	private final Scene scene;
	private final Vec3 anchor;
	private final ItemDisplayElement left;
	private final ItemDisplayElement right;
	private final ItemDisplayElement heart;
	private final ItemDisplayElement flare;
	private final ItemDisplayElement star;
	private final float thickness;
	private final int colour;
	private boolean steep;
	private Vec3 from;
	private Vec3 to;

	private Beam(ServerLevel level, Vec3 from, Vec3 to, Options o, float thin) {
		this.anchor = from;
		this.from = from;
		this.to = to;
		this.thickness = o.thickness();
		this.colour = o.colour();
		this.scene = Scene.at(level, from).budget(SceneVfx.Kind.COSMETIC, 5);
		this.steep = FxMath.steep(to.subtract(from));
		String sprite = steep ? "beam_core" : "beam_side";
		this.left = light(sprite, o.colour(), along(from, to, thin * GLOW, SPREAD));
		this.right = light(sprite, o.colour(), along(from, to, thin * GLOW, -SPREAD));
		this.heart = light(sprite, FxMath.lighten(o.colour(), 0.3), along(from, to, thin * HEART, 0));
		this.flare = light("orb_soft", o.colour(), spot(from, thin * FLARE));
		this.star = light("star4", o.colour(), spot(to, thin * STAR));
		Displays.billboard(flare, Display.BillboardConstraints.CENTER);
		Displays.billboard(star, Display.BillboardConstraints.CENTER);
	}

	private ItemDisplayElement light(String sprite, int colour, Xf xf) {
		return scene.add(Displays.fullBright(Displays.item(Fx.stack(sprite, colour), xf)));
	}

	private void viewRange(float range) {
		for (var element : List.of(left, right, heart, flare, star)) {
			element.setViewRange(range);
		}
	}

	/** One-shot beam: thin at first, flares, then fades. */
	public static Beam fire(ServerLevel level, Vec3 from, Vec3 to, Options options) {
		Beam b = new Beam(level, from, to, options, 0.04f);
		b.viewRange(Math.max(4f, (float) Math.ceil(from.distanceTo(to) / 16.0) + 4f));
		int ticks = Math.max(6, options.ticks());
		b.scene.at(1, () -> b.size(options.thickness() * 1.7f, 2));
		b.scene.at(3, () -> b.size(options.thickness(), 2));
		b.scene.at(ticks - 3, () -> b.size(0.02f, 3));
		b.scene.lifetime(ticks);
		if (options.particles() && !b.scene.isSkipped()) {
			b.scene.at(1, () -> {
				Sfx.line(level, from, to, ParticleTypes.END_ROD, 1.2);
				Sfx.burst(level, from, ParticleTypes.END_ROD, 6, 0.12);
				Sfx.burst(level, to, ParticleTypes.END_ROD, 10, 0.2);
			});
		}
		Sfx.play(level, from, SoundEvents.BEACON_ACTIVATE, 0.6f, 1.6f);
		Sfx.play(level, from, SoundEvents.FIREWORK_ROCKET_BLAST, 0.5f, 0.8f);
		b.scene.start();
		return b;
	}

	/** Open-ended beam for channels; re-aim it with {@link #aim} and end it with {@link #stop}. */
	public static Beam sustain(ServerLevel level, Vec3 from, Vec3 to, Options options) {
		Beam b = new Beam(level, from, to, options, 0.04f);
		b.viewRange(16f);
		b.scene.at(1, () -> b.size(options.thickness(), 2));
		if (options.particles()) {
			b.scene.every(6, () -> Sfx.line(level, b.from, b.to, ParticleTypes.END_ROD, Math.max(2.5, b.from.distanceTo(b.to) / 36.0)));
		}
		b.scene.start();
		return b;
	}

	/** Tall event beacon that pulses until {@code ticks} are up. */
	public static Beam sky(ServerLevel level, Vec3 pos, int ticks, int colour) {
		Vec3 top = pos.add(0, 320, 0);
		Options o = new Options(colour, 1.4f, ticks, false);
		Beam b = new Beam(level, pos, top, o, 0.1f);
		b.viewRange(32);
		b.scene.at(1, () -> b.size(o.thickness(), 10));
		boolean[] wide = {false};
		b.scene.every(30, () -> {
			wide[0] = !wide[0];
			b.size(o.thickness() * (wide[0] ? 1.25f : 1f), 30);
		});
		b.scene.every(20, () -> Sfx.circle(level, pos.add(0, 0.2, 0), 2.5, ParticleTypes.END_ROD, 12));
		Sfx.play(level, pos, SoundEvents.BEACON_ACTIVATE, 2f, 0.7f);
		b.scene.lifetime(ticks).start();
		return b;
	}

	/** Moves the beam to the new end points, gliding over a few ticks. */
	public void aim(Vec3 newFrom, Vec3 newTo) {
		if (newFrom.equals(from) && newTo.equals(to)) {
			return;
		}
		from = newFrom;
		to = newTo;
		if (steep != FxMath.steep(to.subtract(from))) {
			steep = !steep;
			String sprite = steep ? "beam_core" : "beam_side";
			left.setItem(Fx.stack(sprite, colour));
			right.setItem(Fx.stack(sprite, colour));
			heart.setItem(Fx.stack(sprite, FxMath.lighten(colour, 0.3)));
			size(thickness, 0);
			return;
		}
		size(thickness, AIM_TICKS);
	}

	public void stop() {
		size(0.02f, 3);
		scene.at(scene.age() + 3, scene::stop);
		scene.touch();
	}

	public Scene scene() {
		return scene;
	}

	private void size(float width, int ticks) {
		scene.tween(left, along(from, to, width * GLOW, SPREAD), ticks);
		scene.tween(right, along(from, to, width * GLOW, -SPREAD), ticks);
		scene.tween(heart, along(from, to, width * HEART, 0), ticks);
		scene.tween(flare, spot(from, width * FLARE), ticks);
		scene.tween(star, spot(to, width * STAR), ticks);
	}

	/** A plane of light stretched from one end to the other. */
	private Xf along(Vec3 a, Vec3 b, float width, double roll) {
		Vec3 d = b.subtract(a);
		float length = (float) d.length();
		return Xf.at(a.add(b).scale(0.5).subtract(anchor)).rotate(FxMath.along(d, roll)).scale(steep ? width : length, steep ? length : width, 1);
	}

	private Xf spot(Vec3 at, float size) {
		return Xf.at(at.subtract(anchor)).scale(size);
	}
}
