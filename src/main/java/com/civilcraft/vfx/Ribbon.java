package com.civilcraft.vfx;

import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.function.Supplier;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

/** A ribbon of light that follows a moving point: one stretched streak per stretch of path, thin and dim at the tail. */
public final class Ribbon {
	public static final int POINTS = 12;
	public static final int COST = TrailPath.pieces(POINTS);
	private static final int FADE = 6;

	private Ribbon() {
	}

	/** Trails behind an entity for {@code ticks}. {@code width} is the ribbon's width in blocks at the head. */
	public static Scene follow(Entity entity, int rgb, double width, int ticks) {
		Scene sc = Scene.on(entity).budget(SceneVfx.Kind.COSMETIC, COST).javaOnly();
		run(sc, () -> entity.position().add(0, entity.getBbHeight() * 0.5, 0), rgb, width, ticks);
		return sc.lifetime(Math.max(FADE + 2, ticks) + FADE).start();
	}

	/** Trails behind whatever {@code head} returns each tick, such as a projectile; null means it has gone. */
	public static Scene follow(ServerLevel level, Vec3 start, Supplier<Vec3> head, int rgb, double width, int ticks) {
		Scene sc = Scene.at(level, start).budget(SceneVfx.Kind.COSMETIC, COST).javaOnly();
		run(sc, head, rgb, width, ticks);
		return sc.lifetime(Math.max(FADE + 2, ticks) + FADE).start();
	}

	private static void run(Scene sc, Supplier<Vec3> source, int rgb, double width, int ticks) {
		int live = Math.max(FADE + 2, ticks);
		TrailPath path = new TrailPath(POINTS, 0.35);
		ItemDisplayElement[] pieces = new ItemDisplayElement[COST];
		int[] tints = new int[COST];
		for (int i = 0; i < pieces.length; i++) {
			pieces[i] = sc.add(Displays.fullBright(Displays.item(Fx.stack("cross_trail_streak", rgb), Xf.at(0, 0, 0).scale(0.01f))));
			tints[i] = -1;
		}
		boolean[] gone = {false};
		sc.every(1, () -> {
			Vec3 now = gone[0] || sc.age() > live ? null : source.get();
			if (now == null) {
				gone[0] = true;
				path.decay();
			} else if (!path.offer(now)) {
				path.follow(now);
			}
			if (now != null && sc.age() % 2 == 0) {
				Viewers.particle(sc.level(), now, Viewers.dust(rgb, 1.0f), 1, 0.04, 0.04, 0.04, 0);
				if (sc.age() % 6 == 0) {
					Viewers.particle(sc.level(), now, ParticleTypes.END_ROD, 1, 0.05, 0.05, 0.05, 0.01);
				}
			}
			if (sc.age() % 2 == 0) {
				layout(sc, path, pieces, tints, rgb, width);
			}
		});
	}

	private static void layout(Scene sc, TrailPath path, ItemDisplayElement[] pieces, int[] tints, int rgb, double width) {
		Vec3 origin = sc.pos();
		int n = path.segments();
		for (int i = 0; i < pieces.length; i++) {
			if (i >= n) {
				sc.tween(pieces[i], Xf.at(0, 0, 0).scale(0.01f), 2);
				continue;
			}
			Vec3 a = path.get(i);
			Vec3 b = path.get(i + 1);
			Vec3 d = b.subtract(a);
			float len = (float) d.length();
			float w = (float) Math.max(0.05, path.width(i, width * 0.12, width));
			Vec3 mid = a.add(d.scale(0.5)).subtract(origin);
			sc.tween(pieces[i], Xf.at(mid).rotate(FxMath.alongY(d.x, d.y, d.z)).scale(w, Math.max(0.05f, len * 1.15f), w), 2);
			int tint = FxMath.dim(rgb, path.glow(i));
			if (tint != tints[i]) {
				pieces[i].setItem(Fx.stack("cross_trail_streak", tint));
				tints[i] = tint;
			}
		}
	}
}
