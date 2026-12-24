package com.civilcraft.vfx;

import eu.pb4.polymer.virtualentity.api.elements.BlockDisplayElement;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import net.minecraft.core.particles.ColorParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Display;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * A tumbling mass that speeds up as it falls, trailing layered flame and embers. A ring marker closes in on the landing spot while it
 * comes, and the landing is a flash, a shock ring, flying debris, smoke and a scorch patch that cools and shrinks away.
 */
public final class Meteor {
	/** {@code lateral} is how far sideways the mass starts, so it arrives on a slant. */
	public record Options(int ticks, double height, double lateral, float size, BlockState block, int colour) {
		public static final Options DEFAULT = new Options(28, 45, 14, 3f, Blocks.MAGMA_BLOCK.defaultBlockState(), 0xFF7A1A);
	}

	/** Nested translucent flame boxes: wide and short near the mass, thin and long behind it, so the overlap glows. */
	private static final float[] FLAME_WIDTH = {1.0f, 0.75f, 0.5f, 0.3f};
	private static final float[] FLAME_LENGTH = {0.4f, 0.6f, 0.85f, 1.0f};
	private static final int TAIL = FLAME_WIDTH.length + 1;
	/** Pack art that rides along: a glow round the mass, three embers and the ground marker. */
	private static final int ART = 5;
	private static final int STEP = 2;
	private static final int SCORCH_TICKS = 70;

	private Meteor() {
	}

	/**
	 * {@code onImpact} runs on the landing tick even when the visual was skipped for budget reasons, so it is
	 * safe to hang gameplay (damage, spawns) on it.
	 */
	public static Scene fall(ServerLevel level, Vec3 target, Options o, Runnable onImpact) {
		Scene scene = Scene.at(level, target).budget(SceneVfx.Kind.COSMETIC, TAIL + 1);
		Scene art = Scene.at(level, target).budget(SceneVfx.Kind.COSMETIC, ART).javaOnly();
		double heading = level.getRandom().nextDouble() * Math.PI * 2;
		Vec3 start = new Vec3(Math.cos(heading) * o.lateral(), o.height(), Math.sin(heading) * o.lateral());
		Vec3 back = start.normalize();
		float size = o.size();
		float tail = (float) Math.min(o.height() * 0.6, 12 + size * 3);
		int fall = Math.max(4, o.ticks());
		int colour = o.colour();
		double reach = size * 2.4;

		BlockDisplayElement mass = scene.add(Displays.fullBright(Displays.block(o.block(), Xf.at(start).scale(size).centered())));
		BlockDisplayElement[] flame = new BlockDisplayElement[TAIL];
		for (int i = 0; i < TAIL; i++) {
			// Each layer is a little hotter than the one outside it, ending in a near white core.
			BlockState state = i < FLAME_WIDTH.length ? Displays.glass(FxMath.lighten(colour, 0.16 * i)) : Displays.concrete(FxMath.lighten(colour, 0.85));
			flame[i] = scene.add(Displays.fullBright(Displays.block(state, flamePose(start, back, size, tail * 0.45f, i))));
		}

		// Pack art: a bloom on the mass, embers shaken off the tail, and the marker that closes in on the landing spot.
		float bloom = size * 3.2f;
		ItemDisplayElement glow = art.add(Displays.billboard(Displays.fullBright(Displays.item(Fx.stack("glow_wide", colour), Xf.at(start).scale(bloom))), Display.BillboardConstraints.CENTER));
		ItemDisplayElement[] ember = new ItemDisplayElement[3];
		for (int k = 0; k < ember.length; k++) {
			ember[k] = art.add(Displays.billboard(Displays.fullBright(Displays.item(Fx.stack("ember", FxMath.lighten(colour, 0.3)), Xf.at(start).scale(0.01f))), Display.BillboardConstraints.CENTER));
		}
		float markerSize = (float) (reach * 2 * 32 / 30.0);
		Xf markerFar = Xf.at(0, 0.07, 0).rotX(90).scale(markerSize * 1.5f);
		ItemDisplayElement marker = art.add(Displays.fullBright(Displays.item(Fx.stack("target_ring", colour), markerFar)));

		scene.at(1, () -> {
			Sfx.play(level, target.add(start.scale(0.5)), SoundEvents.BLAZE_SHOOT.value(), 2f, 0.5f);
			Sfx.play(level, target.add(start.scale(0.5)), SoundEvents.FIRECHARGE_USE, 2f, 0.6f);
		});
		// The path is stepped every couple of ticks along a curve that speeds up; the client glides between the steps.
		for (int tick = 1; tick <= fall; tick += STEP) {
			int span = Math.min(STEP, 1 + fall - tick);
			double t = Math.min(1, (tick - 1 + span) / (double) fall);
			double p = Timing.fall(t);
			Vec3 at = start.scale(1 - p);
			float spin = (float) (t * 1.0);
			scene.at(tick, () -> {
				scene.tween(mass, Xf.at(at.x, at.y + size / 2 * p, at.z).scale(size).centered().rotX(120 * spin).rotY(140 * spin), span);
				for (int i = 0; i < TAIL; i++) {
					scene.tween(flame[i], flamePose(at, back, size, tail * (float) (0.45 + 0.55 * p), i).move(0, size / 2 * p, 0), span);
				}
			});
			art.at(tick, () -> {
				art.tween(glow, Xf.at(at.x, at.y + size / 2 * p, at.z).scale(bloom * (float) (0.8 + 0.4 * p)), span);
				for (int k = 0; k < ember.length; k++) {
					// Embers hang back along the tail at different distances and drift off to one side.
					double along = tail * (0.2 + 0.25 * k) * (0.45 + 0.55 * p);
					Vec3 e = at.add(back.scale(along)).add(Math.sin(heading + k * 2.1) * size * 0.4, size * 0.15 * k, Math.cos(heading + k * 2.1) * size * 0.4);
					art.tween(ember[k], Xf.at(e.x, e.y + size / 2 * p, e.z).scale(size * (0.28f - 0.06f * k)), span);
				}
				// Closes in from half as big again and arrives as the mass does, turning as it goes.
				float closing = (float) (markerSize * (1 + 0.5 * (1 - Ease.IN_OUT_SINE.at(t))));
				art.tween(marker, Xf.at(0, 0.07, 0).rotY(40 * (float) (1 - t)).rotX(90).scale(closing), span);
			});
		}
		scene.every(STEP, () -> {
			double p = Timing.fall(Geo.clamp01((scene.age() - 1.0) / fall));
			Vec3 at = target.add(start.scale(1 - p));
			level.sendParticles(ParticleTypes.FLAME, at.x, at.y, at.z, 5, size * 0.35, size * 0.35, size * 0.35, 0.03);
			level.sendParticles(ParticleTypes.LARGE_SMOKE, at.x, at.y, at.z, 2, size * 0.35, size * 0.35, size * 0.35, 0.02);
			Vec3 behind = at.add(back.scale(tail * 0.5 * (0.45 + 0.55 * p)));
			level.sendParticles(ParticleTypes.LAVA, behind.x, behind.y, behind.z, 2, size * 0.3, size * 0.3, size * 0.3, 0);
			level.sendParticles(ParticleTypes.SMALL_FLAME, behind.x, behind.y, behind.z, 4, size * 0.5, size * 0.5, size * 0.5, 0.05);
			// Bedrock does not get the pack art: coloured dust along the tail and a ring on the ground stand in for it.
			Viewers.line(level, at, at.add(back.scale(tail * 0.6 * (0.45 + 0.55 * p))), Viewers.dust(colour, 1.6f), size * 0.8);
			if (scene.age() % 4 == 1) {
				Viewers.ring(level, target.add(0, 0.2, 0), reach * (1 + 0.5 * (1 - p)), Viewers.dust(colour, 1.2f), (int) Math.max(12, Math.min(40, reach * 6)));
			}
		});
		art.at(1 + fall, () -> {
			// The marker flashes white as the mass lands and the rest of the art goes with it.
			marker.setItem(Fx.stack("target_ring", 0xFFFFFF));
			art.tween(marker, Xf.at(0, 0.07, 0).rotX(90).scale(markerSize * 1.2f), 2);
			art.tween(glow, Xf.at(0, size / 2, 0).scale(0.01f), 1);
			for (ItemDisplayElement e : ember) {
				art.tween(e, Xf.at(0, size / 2, 0).scale(0.01f), 1);
			}
		});
		art.at(fall + 4, () -> art.tween(marker, Xf.at(0, 0.07, 0).rotX(90).scale(0.01f), 2));
		scene.at(1 + fall, () -> {
			scene.remove(mass);
			for (BlockDisplayElement e : flame) {
				scene.remove(e);
			}
			impact(level, target, size, o);
			onImpact.run();
		});
		art.lifetime(fall + 8).start();
		return scene.lifetime(fall + 3).start();
	}

	/** The last box is the thin hot core; all of them start at the mass and point back along the trail. */
	private static Xf flamePose(Vec3 at, Vec3 back, float size, float tail, int i) {
		boolean core = i == FLAME_WIDTH.length;
		float width = size * (core ? 0.16f : 0.9f * FLAME_WIDTH[i]);
		float length = tail * (core ? 0.8f : FLAME_LENGTH[i]);
		return Xf.at(at).aim(back.x, back.y, back.z).scale(width, width, length).pivot(0.5f, 0.5f, 0);
	}

	private static void impact(ServerLevel level, Vec3 target, float size, Options o) {
		Vec3 flash = target.add(0, 0.6, 0);
		int colour = o.colour();
		level.sendParticles(ColorParticleOption.create(ParticleTypes.FLASH, colour), flash.x, flash.y, flash.z, 1, 0, 0, 0, 0);
		Vfx.flash(level, flash.add(0, size * 0.4, 0), size * 2.2, colour);
		Sfx.burst(level, flash, ParticleTypes.EXPLOSION, 3, 0);
		Sfx.burst(level, flash, ParticleTypes.LAVA, 24, 0.5);
		Sfx.burst(level, flash, ParticleTypes.FLAME, 40, 0.25);
		Sfx.burst(level, flash.add(0, 0.5, 0), ParticleTypes.LARGE_SMOKE, 16, 0.12);
		Viewers.sphere(level, flash, size * 1.4, Viewers.dust(colour, 2.0f), 24);
		Wave.ring(level, target, size * 3.2, colour, 12);
		Shockwave.ring(level, target, size * 2.4, new Shockwave.Options(3, 0.7, 2, 1.0));
		Burst.sphere(level, flash, size * 1.6, o.block(), new Burst.Options(10, 4, 1, 10, size * 0.22f));
		// Smoke that billows up after the light has gone, a dark puff low and a paler one higher.
		Scene smoke = Scene.at(level, target);
		smoke.at(3, () -> {
			Vfx.puff(level, target.add(0, size * 0.5, 0), size * 2.4, 0x3A3632);
			Vfx.puff(level, target.add(size * 0.3, size * 1.3, 0), size * 1.8, 0x5A5650);
		});
		smoke.lifetime(5).start();
		scorch(level, target, size, colour);
		Sfx.impactStack(level, target, size / 2);
	}

	/** A dark patch with glowing cracks that cools through four drawings, then shrinks away. */
	private static void scorch(ServerLevel level, Vec3 target, float size, int colour) {
		Scene sc = Scene.at(level, target).budget(SceneVfx.Kind.COSMETIC, 1).javaOnly();
		float width = (float) (size * 2.2 * 32 / 30.0);
		float turn = level.getRandom().nextFloat() * 360;
		ItemDisplayElement patch = sc.add(Displays.skyLit(Displays.item(Fx.stack("scorch_0", colour), Xf.at(0, 0.06, 0).rotY(turn).rotX(90).scale(0.01f))));
		sc.at(1, () -> sc.tween(patch, Xf.at(0, 0.06, 0).rotY(turn).rotX(90).scale(width * 0.8f), 2));
		sc.at(3, () -> sc.tween(patch, Xf.at(0, 0.06, 0).rotY(turn).rotX(90).scale(width), 3));
		int cold = 0x2E2824;
		int[] at = {6, 18, 34, 48};
		for (int f = 0; f < at.length; f++) {
			int frame = f;
			sc.at(at[f], () -> patch.setItem(Fx.stack("scorch_" + frame, Timing.cooled(frame / 3.0, 0xFF9A40, cold))));
		}
		sc.at(SCORCH_TICKS - 12, () -> sc.tween(patch, Xf.at(0, 0.06, 0).rotY(turn).rotX(90).scale(width * 0.6f), 12));
		sc.at(SCORCH_TICKS - 1, () -> sc.tween(patch, Xf.at(0, 0.06, 0).rotY(turn).rotX(90).scale(0.01f), 1));
		sc.lifetime(SCORCH_TICKS + 1).start();
	}
}
