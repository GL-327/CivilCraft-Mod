package com.civilcraft.vfx;

import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.function.BiFunction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Display;
import net.minecraft.world.phys.Vec3;

/**
 * A one shot animated sprite on an item display. The pack holds each frame as its own sprite ({@code name_0}, {@code name_1}...),
 * and the server swaps the item as the effect runs, so the animation always starts on frame 0 whatever the client clock says.
 * Size follows an easing curve and the tint blends towards {@code fadeTo} over the last of the run.
 */
public final class Flipbook {
	public static final int COST = 1;

	/** Builds the pose of the sprite: progress 0..1 and the eased size in blocks. */
	@FunctionalInterface
	public interface Pose extends BiFunction<Double, Float, Xf> {
	}

	public static final class Spec {
		final String base;
		final int frames;
		final int ticks;
		final float from;
		final float to;
		final int rgb;
		Ease ease = Ease.OUT_CUBIC;
		int fadeTo = 0;
		boolean flat;
		float spin;
		Pose pose;

		private Spec(String base, int frames, int ticks, float from, float to, int rgb) {
			this.base = base;
			this.frames = Math.max(1, frames);
			this.ticks = Math.max(2, ticks);
			this.from = from;
			this.to = to;
			this.rgb = rgb;
		}

		/** {@code frames} of 1 names a plain sprite with no numbered frames. {@code size} in blocks grows from {@code from} to {@code to} over {@code ticks}; the sprite faces the viewer. */
		public static Spec of(String base, int frames, int ticks, float from, float to, int rgb) {
			return new Spec(base, frames, ticks, from, to, rgb);
		}

		public Spec ease(Ease e) {
			ease = e;
			return this;
		}

		public Spec flat() {
			flat = true;
			return this;
		}

		public Spec spin(float degrees) {
			spin = degrees;
			return this;
		}

		public Spec fadeTo(int rgb) {
			fadeTo = rgb;
			return this;
		}

		public Spec pose(Pose p) {
			pose = p;
			return this;
		}

		public int ticks() {
			return ticks;
		}

		String frameName(double t) {
			return frames == 1 ? base : base + "_" + Ease.frame(t, frames);
		}

		int tint(double t) {
			return Ease.color(rgb, fadeTo, Ease.IN_QUAD.at((t - 0.45) / 0.55));
		}

		Xf poseAt(Vec3 at, double t) {
			float size = (float) ease.between(from, to, t);
			if (pose != null) {
				return pose.apply(t, size);
			}
			Xf xf = Xf.at(at);
			return flat ? xf.rotY((float) (spin * t)).rotX(90).scale(size) : xf.rotZ((float) (spin * t)).scale(size);
		}
	}

	private Flipbook() {
	}

	/** Adds the animated sprite to a scene at {@code at}, relative to the scene. The scene must live at least {@code ticks + 2}. */
	public static ItemDisplayElement attach(Scene sc, Vec3 at, Spec s) {
		ItemDisplayElement e = Displays.fullBright(Displays.item(Fx.stack(s.frameName(0), s.rgb), Xf.at(at).scale(0.01f)));
		if (!s.flat) {
			Displays.billboard(e, Display.BillboardConstraints.CENTER);
		}
		sc.add(e);
		int[] shown = {-1, -1};
		sc.every(1, () -> {
			int age = sc.age();
			if (age > s.ticks) {
				if (age == s.ticks + 1) {
					sc.tween(e, Xf.at(at).scale(0.01f), 1);
				}
				return;
			}
			double t = age / (double) s.ticks;
			int frame = Ease.frame(t, s.frames);
			int tint = s.tint(t);
			if (frame != shown[0] || tint != shown[1]) {
				e.setItem(Fx.stack(s.frameName(t), tint));
				shown[0] = frame;
				shown[1] = tint;
			}
			sc.tween(e, s.poseAt(at, t), 1);
		});
		return e;
	}

	/** A single animated sprite at a position, as its own scene. */
	public static Scene play(ServerLevel level, Vec3 pos, Spec s) {
		Scene sc = Scene.at(level, pos).budget(SceneVfx.Kind.COSMETIC, COST).javaOnly();
		attach(sc, Vec3.ZERO, s);
		return sc.lifetime(s.ticks + 2).start();
	}
}
