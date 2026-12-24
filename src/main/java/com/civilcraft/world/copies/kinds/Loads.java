package com.civilcraft.world.copies.kinds;

import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.piece.Pyramid;
import com.civilcraft.world.copies.piece.PyramidLand;
import eu.pb4.polymer.virtualentity.api.ElementHolder;
import eu.pb4.polymer.virtualentity.api.attachment.ManualAttachment;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.game.ClientboundBlockUpdatePacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;

/**
 * The stones on the sledges along the ramps of F11. With every swing each of them slides to the end of its sledge that is lower now, and back
 * with the next one. No block is moved for it. Whoever is near is sent a stone that slides and, where its blocks are, others that cannot be
 * seen, so it can still be stood on and clicked. Bedrock keeps the blocks and only hears it.
 */
final class Loads {
	/** How near somebody has to be to see one slide, and how far off they are given the blocks back. */
	private static final double NEAR = 44, GONE = 54;
	/** How far a stone slides out of the middle of its sledge. */
	static final double PLAY = 0.5;

	private final ServerLevel level;
	private final Pyramid pyramid;
	private final Vec3 middle;
	private final Map<Integer, Load> loads = new HashMap<>();

	private static final class Load {
		final int ramp, sledge;
		/** Where the middle of its underside is, and which way is up the ramp. */
		final Vec3 foot, way;
		final double slips;
		final List<BlockPos> blocks = new ArrayList<>();
		final Map<ServerPlayer, Integer> seen = new HashMap<>();
		ElementHolder holder;
		ItemDisplayElement body;
		double off, speed;
		int end, wait;

		Load(int ramp, int sledge, Pyramid pyramid, Vec3 middle) {
			this.ramp = ramp;
			this.sledge = sledge;
			double x = 0, z = 0;
			int low = Pyramid.stand(Pyramid.along(sledge)) + 2;
			for (int u = -3; u <= 1; u++) {
				for (int v = 0; v < 5; v++) {
					int[] at = Pyramid.onSledge(ramp, sledge, u, v);
					x += (at[0] + 0.5) / 25;
					z += (at[1] + 0.5) / 25;
					for (int h = 0; h < 3; h++) {
						blocks.add(pyramid.at(at[0], low + h, at[1]));
					}
				}
			}
			this.foot = middle.add(x, low, z);
			// It lies the way its blocks do: level, and square to the sides of the pyramid.
			int[] front = Pyramid.onSledge(ramp, sledge, 1, 2), back = Pyramid.onSledge(ramp, sledge, 0, 2);
			this.way = new Vec3(front[0] - back[0], 0, front[1] - back[1]);
			// Some of them sit better than others.
			this.slips = 0.3 + 0.02 * Math.floorMod(ramp * 7 + sledge * 3, 10);
		}

		Xf place() {
			return Xf.at(way.scale(off)).aim(way.x, way.y, way.z).scale(3.202f);
		}
	}

	Loads(ServerLevel level, PyramidLand land) {
		this.level = level;
		this.pyramid = land.pyramid;
		this.middle = new Vec3(land.x, PyramidLand.BASE, land.z);
	}

	void tick(long now) {
		if (now % 2 != 0) {
			return;
		}
		List<ServerPlayer> people = level.players();
		if (now % 20 == 0) {
			people.forEach(this::look);
		}
		for (Iterator<Load> all = loads.values().iterator(); all.hasNext(); ) {
			Load load = all.next();
			load.seen.keySet().removeIf(viewer -> {
				if (people.contains(viewer) && viewer.position().distanceToSqr(load.foot) < GONE * GONE) {
					return false;
				}
				leave(load, viewer);
				return true;
			});
			boolean stands = level.isLoaded(load.blocks.getFirst()) && !level.getBlockState(load.blocks.getFirst()).isAir();
			if (!stands || people.stream().noneMatch(each -> each.position().distanceToSqr(load.foot) < GONE * GONE)) {
				close(load);
				all.remove();
				continue;
			}
			slide(load, people);
		}
	}

	/** Finds the sledges about somebody that have a stone on them. */
	private void look(ServerPlayer player) {
		for (int ramp = 0; ramp < 4; ramp++) {
			for (int k = 0; k < Pyramid.SLEDGES; k++) {
				int key = ramp * 100 + k;
				if (loads.containsKey(key) || Pyramid.corner(Pyramid.along(k)) || ramp == 0 && k == Pyramid.CAMP_SLEDGE) {
					continue;
				}
				int[] at = Pyramid.onSledge(ramp, k, 0, 2);
				if (player.position().distanceToSqr(middle.add(at[0], Pyramid.stand(Pyramid.along(k)) + 2, at[1])) < NEAR * NEAR) {
					Load load = new Load(ramp, k, pyramid, middle);
					if (level.isLoaded(load.blocks.getFirst()) && !level.getBlockState(load.blocks.getFirst()).isAir()) {
						loads.put(key, load);
					}
				}
			}
		}
	}

	private void slide(Load load, List<ServerPlayer> people) {
		Vec3 lean = PlumbLine.at(level, load.foot);
		double with = lean.x * load.way.x + lean.z * load.way.z;
		if (Math.abs(with) > load.slips && load.end != (with > 0 ? 1 : -1)) {
			load.end = with > 0 ? 1 : -1;
			load.speed = 0;
			load.wait = 3;
		}
		if (load.end == 0) {
			return;
		}
		if (load.holder == null) {
			load.holder = new ElementHolder();
			load.body = load.holder.addElement(Displays.viewRange(Displays.skyLit(Displays.item(PlumbSight.stack(pyramid.white(load.ramp, load.sledge) ? "stone" : "stone_rough", 0xFFFFFF), load.place())), 3));
			new ManualAttachment(load.holder, level, () -> load.foot);
		}
		for (ServerPlayer each : people) {
			if (!load.seen.containsKey(each) && !Viewers.bedrock(each) && each.position().distanceToSqr(load.foot) < NEAR * NEAR) {
				load.seen.put(each, 0);
				load.holder.startWatching(each.connection);
			}
		}
		// The blocks go once the stone that takes their place has arrived.
		load.seen.replaceAll((viewer, age) -> {
			if (age == 2) {
				load.blocks.forEach(at -> viewer.connection.send(new ClientboundBlockUpdatePacket(at, Blocks.BARRIER.defaultBlockState())));
			}
			return age + 1;
		});
		double left = load.end * PLAY - load.off;
		if (left != 0 && load.wait-- <= 0) {
			if (load.speed == 0) {
				Acts.sound(level, load.foot, "block.grindstone.use", 1.3, 0.5);
			}
			load.speed = Math.min(0.13, load.speed + 0.012);
			load.off += Math.clamp(left, -load.speed, load.speed);
			Displays.tween(load.body, load.place(), 3);
			Vec3 front = load.foot.add(load.way.scale(load.off + load.end * 2.6));
			level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, level.getBlockState(load.blocks.getFirst())), front.x, front.y + 0.1, front.z, 3, Math.abs(load.way.z) * 1.8 + 0.1, 0.05, Math.abs(load.way.x) * 1.8 + 0.1, 0.02);
			if (load.off == load.end * PLAY) {
				Acts.sound(level, load.foot, "block.deepslate.place", 1.4, 0.5);
				Acts.sound(level, load.foot, "block.wood.hit", 1.3, 0.5);
			}
		}
		load.holder.tick();
	}

	/** Gives somebody the blocks back as they are, but not once they have died and come back somewhere else over the same connection. */
	private void leave(Load load, ServerPlayer viewer) {
		if (viewer.connection.player == viewer && viewer.level() == level && !viewer.hasDisconnected()) {
			load.blocks.forEach(at -> viewer.connection.send(new ClientboundBlockUpdatePacket(at, level.getBlockState(at))));
		}
		load.holder.stopWatching(viewer.connection);
	}

	private void close(Load load) {
		load.seen.keySet().forEach(viewer -> leave(load, viewer));
		load.seen.clear();
		if (load.holder != null) {
			load.holder.destroy();
		}
	}

	void close() {
		loads.values().forEach(this::close);
		loads.clear();
	}
}
