package com.civilcraft.world.labs;

import com.civilcraft.core.text.Txt;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Ease;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Glow;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Vfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Wave;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.Film;
import com.civilcraft.world.station.Dressing;
import eu.pb4.polymer.virtualentity.api.elements.BlockDisplayElement;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * How a doorway looks. While it is being rebuilt, a pale outline shows every piece still to go in. The leaves of the iris are drawn
 * and slide back into the ring when a copy is dialled. Then the ring is a window: {@link Film} shows the copy behind it, and sparks
 * jump from the segments to its rim. Starting it up, dialling and walking through each have their own show.
 */
final class DoorLook {
	static final int IDLE = 0x8FD8FF;
	private static final int GHOST = 0x55D8FF;
	private static final int GOLD = 0xFFC23A;
	private static final int MAX_GHOSTS = 96;
	/** In parts of 64 blocks. */
	private static final float GHOST_RANGE = 0.45f;
	private static final BlockState LEAF = Blocks.COPPER_BLOCK.waxed().exposed().defaultBlockState();
	private DoorLook() {
	}

	// standing look

	static Scene build(ServerLevel level, Door door, Parts.Progress progress) {
		Vec3 film = door.film();
		Copy copy = door.dialled == null ? null : Copies.byLabel(door.dialled);
		boolean running = Parts.running(progress);
		boolean open = running && copy != null;
		List<BlockPos> ghosts = ghosts(door, progress);
		Scene frame = Scene.at(level, film).budget(SceneVfx.Kind.ESSENTIAL, ghosts.size() + DoorMarkers.LEAVES);
		for (BlockPos cell : ghosts) {
			var ghost = Displays.glow(Displays.fullBright(Displays.block(Displays.glass(GHOST),
				Xf.at(Vec3.atCenterOf(cell).subtract(film)).scale(0.8f).centered())), GHOST);
			// The glow goes through walls, so it is for whoever works on the doorway and not for the rest of the town.
			ghost.setViewRange(GHOST_RANGE);
			frame.add(ghost);
		}
		leaves(frame, door, open);
		Dressing.label(frame, door.opening() + 2.2, Txt.of(title(door, progress, copy)));
		if (running) {
			Scene light = film(level, door, open ? copy.colour : IDLE, open ? copy : null);
			frame.onEnd(light::stop);
		}
		return frame.start();
	}

	private static String title(Door door, Parts.Progress progress, Copy copy) {
		if (!progress.built()) {
			return door.fromNothing ? "&7&lDOORWAY &8being built" : "&8&lBROKEN DOORWAY";
		}
		if (!progress.desk()) {
			return "&8&lDOORWAY &7no desk";
		}
		if (!progress.started()) {
			return "&7&lDOORWAY &8not started";
		}
		return copy == null ? "&b&lDOORWAY" : copy.tint() + "&l" + copy.name.toUpperCase(Locale.ROOT) + " &7" + copy.label;
	}

	/** Every cell still to be filled for the steps open now. */
	static List<BlockPos> ghosts(Door door, Parts.Progress progress) {
		List<BlockPos> cells = new ArrayList<>();
		for (Parts.Step step : Parts.open(progress)) {
			switch (step) {
				case RING -> door.markers().toFit(door.fromNothing).stream().filter(n -> !door.segments.contains(n)).forEach(n -> cells.addAll(door.segmentCells(n)));
				case LEAVES -> {
					for (int n = 1; n <= DoorMarkers.LEAVES; n++) {
						if (!door.leaves.contains(n)) {
							cells.addAll(door.leafCells(n));
						}
					}
				}
				case COOLANT -> cells.addAll(door.coolantCells().subList(Math.min(door.coolant, door.coolantCells().size()), door.coolantCells().size()));
				case CABLE -> cells.addAll(door.cableCells().subList(Math.min(door.cable, door.cableCells().size()), door.cableCells().size()));
				case POWER -> cells.addAll(Fitting.generatorCells(door));
				case START -> {
				}
			}
		}
		return cells.size() > MAX_GHOSTS ? cells.subList(0, MAX_GHOSTS) : cells;
	}

	/** The fitted leaves. When the doorway opens they slide out into the ring and thin to an edge. */
	private static void leaves(Scene frame, Door door, boolean open) {
		Vec3 film = door.film();
		float yaw = yaw(door);
		for (int n : door.leaves) {
			List<BlockPos> cells = door.leafCells(n);
			Vec3 middle = Vec3.atCenterOf(cells.get(1)).subtract(film);
			middle = middle.subtract(door.axis().scale(middle.dot(door.axis())));
			boolean upright = cells.get(0).getY() != cells.get(2).getY();
			float across = upright ? 1f : 3f;
			float up = upright ? 3f : 1f;
			Xf shut = Xf.at(middle).rotY(yaw).scale(across, up, 0.3f).centered();
			BlockDisplayElement leaf = frame.add(Displays.block(LEAF, shut));
			if (open) {
				Vec3 out = middle.normalize();
				Xf away = Xf.at(middle.add(out.scale(0.9))).rotY(yaw).scale(upright ? 0.4f : 2.6f, upright ? 2.6f : 0.4f, 0.2f).centered();
				frame.at(3, () -> frame.tween(leaf, away, 12));
			}
		}
	}

	private static float yaw(Door door) {
		return Math.abs(door.axis().x) > 0.5 ? 90 : 0;
	}

	/** The light in the ring: the copy it leads to, seen through it. A doorway that runs with nothing dialled shows only a pale rim. */
	private static Scene film(ServerLevel level, Door door, int colour, Copy copy) {
		Vec3 film = door.film();
		Vec3 axis = door.axis();
		float yaw = yaw(door);
		float size = (float) (door.opening() * 2);
		Scene sc = Scene.at(level, film).budget(SceneVfx.Kind.ESSENTIAL, 4);
		ItemDisplayElement halo = sc.add(sprite("halo", lighten(colour, 0.5), flat(axis.scale(0.03), yaw, 0, 0.01f)));
		ItemDisplayElement bloom = sc.add(sprite("glow_wide", Ease.color(colour, 0, 0.55), flat(axis.scale(-0.06), yaw, 0, 0.01f)));
		sc.at(2, () -> {
			sc.tween(halo, flat(axis.scale(0.03), yaw, 0, size * 1.16f), 10);
			sc.tween(bloom, flat(axis.scale(-0.06), yaw, 0, size * 1.15f), 10);
		});
		if (copy == null) {
			sc.every(20, () -> ringOf(level, door, ParticleTypes.END_ROD, 8, false));
			return sc.start();
		}
		List<Vec3> grips = new ArrayList<>();
		for (int n = 1; n <= DoorMarkers.SEGMENTS; n++) {
			grips.add(door.segmentMiddle(n).subtract(film));
		}
		Film light = Film.hang(sc, Vec3.ZERO, Direction.getApproximateNearest(axis), size, size, true, Film.View.of(copy)).live(grips);
		sc.at(4, () -> light.open(14));
		return sc.start();
	}

	private static ItemDisplayElement sprite(String name, int rgb, Xf xf) {
		return Displays.fullBright(Displays.item(Fx.stack(name, rgb), xf));
	}

	/** A flat sprite standing in the ring's plane, turned {@code spin} degrees in it. */
	private static Xf flat(Vec3 at, float yaw, float spin, float size) {
		return Xf.at(at).rotY(yaw).rotZ(spin).scale(size);
	}

	private static int lighten(int rgb, double k) {
		return Ease.color(rgb, 0xFFFFFF, k);
	}

	/** Points round the inside of the ring in its plane. Bedrock only when {@code bedrock}, everybody otherwise. */
	private static void ringOf(ServerLevel level, Door door, net.minecraft.core.particles.ParticleOptions type, int points, boolean bedrock) {
		Vec3 film = door.film();
		double r = door.opening();
		for (int i = 0; i < points; i++) {
			double angle = Math.PI * 2 * i / points + level.getRandom().nextDouble() * 0.3;
			Vec3 at = film.add(door.across().scale(Math.cos(angle) * r)).add(0, Math.sin(angle) * r, 0);
			if (bedrock) {
				Viewers.particle(level, at, type, 1, 0, 0, 0, 0);
			} else {
				level.sendParticles(type, at.x, at.y, at.z, 1, 0.02, 0.02, 0.02, 0.01);
			}
		}
	}

	// shows

	/** The start-up: the generator catches, power runs down the cable, frost runs down the pipe, the segments light round the ring and the film opens. */
	static void startUp(ServerLevel level, Door door, Runnable done) {
		Vec3 film = door.film();
		Vec3 generator = Vec3.atCenterOf(Fitting.bedMiddle(door).above(2));
		Scene sc = Scene.at(level, film).budget(SceneVfx.Kind.ESSENTIAL, 1).lifetime(110);
		sc.at(1, () -> {
			Sfx.play(level, generator, SoundEvents.BEACON_POWER_SELECT, 1.2f, 0.5f);
			Sfx.play(level, generator, SoundEvents.PISTON_EXTEND, 1f, 0.5f);
			Vfx.flash(level, generator.add(0, 0.6, 0), 2.6, GOLD);
			Sfx.burst(level, generator, ParticleTypes.LARGE_SMOKE, 14, 0.05);
		});
		List<BlockPos> cable = door.cableCells();
		for (int i = 0; i < cable.size(); i++) {
			Vec3 at = Vec3.atCenterOf(cable.get(i)).add(0, 0.6, 0);
			sc.at(8 + i * 3, () -> {
				Glow.pulse(level, at, 0.45, 0x7FD4FF, 10);
				Sfx.burst(level, at, ParticleTypes.ELECTRIC_SPARK, 6, 0.08);
				Sfx.play(level, at, SoundEvents.COPPER_BULB_TURN_ON, 0.5f, 1.6f);
			});
		}
		List<BlockPos> coolant = door.coolantCells();
		for (int i = 0; i < coolant.size(); i++) {
			Vec3 at = Vec3.atCenterOf(coolant.get(i)).add(0, 0.6, 0);
			sc.at(6 + i * 2, () -> Sfx.burst(level, at, ParticleTypes.SNOWFLAKE, 8, 0.03));
		}
		sc.at(6, () -> Sfx.play(level, film, SoundEvents.POWDER_SNOW.placeSound().orElseThrow().value(), 1.2f, 0.5f));
		int lit = 40;
		for (int n = 1; n <= DoorMarkers.SEGMENTS; n++) {
			Vec3 middle = door.segmentMiddle(n);
			float pitch = 0.6f + n * 0.12f;
			sc.at(lit + n * 5, () -> {
				Glow.pulse(level, middle, 0.9, GOLD, 34);
				Sfx.play(level, middle, SoundEvents.NOTE_BLOCK_CHIME.value(), 1.2f, pitch);
			});
		}
		sc.at(lit + 46, () -> {
			Vfx.flash(level, film, 6.5, IDLE);
			Vfx.nova(level, film, 3.2, 0xFFFFFF);
			Wave.ring(level, Vec3.atBottomCenterOf(door.ringAt(door.markers().centre()).below(3)), 7, IDLE, 20);
			Sfx.play(level, film, SoundEvents.BEACON_ACTIVATE, 1.6f, 0.7f);
			Sfx.play(level, film, SoundEvents.END_PORTAL_SPAWN, 0.5f, 1.3f);
			Sfx.sphere(level, film, door.opening(), ParticleTypes.REVERSE_PORTAL, 40);
		});
		sc.at(lit + 52, done);
		sc.start();
	}

	/** The film goes out in a flash of the new colour before it opens again on the new copy. */
	static void change(ServerLevel level, Door door, Copy copy) {
		Vec3 film = door.film();
		Vfx.flash(level, film, 4.8, copy.colour);
		Vfx.nova(level, film, 2.4, lighten(copy.colour, 0.3));
		Sfx.play(level, film, SoundEvents.RESPAWN_ANCHOR_CHARGE, 1.2f, 0.8f);
		Sfx.play(level, film, SoundEvents.AMETHYST_BLOCK_RESONATE, 1f, 0.6f);
		ringOf(level, door, Viewers.dust(copy.colour, 1.6f), 24, true);
	}

	/** Somebody went through: a flash where they stood and a ring at their feet. */
	static void passage(ServerLevel level, Vec3 at, int colour) {
		Vfx.flash(level, at.add(0, 1, 0), 3.2, colour);
		Vfx.puff(level, at.add(0, 0.6, 0), 1.6, Ease.color(colour, 0, 0.5));
		Wave.ring(level, at, 2.6, colour, 12);
	}
}
