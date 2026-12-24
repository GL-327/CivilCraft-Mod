package com.civilcraft.world.copies.kinds;

import com.civilcraft.core.Ids;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.FarView;
import com.civilcraft.world.copies.piece.FlightLand;
import com.civilcraft.world.copies.piece.Machine;
import eu.pb4.polymer.virtualentity.api.ElementHolder;
import eu.pb4.polymer.virtualentity.api.attachment.ManualAttachment;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.CustomModelData;
import net.minecraft.world.phys.Vec3;

/**
 * What one person sees of F12 that is no block: both propellers turning, and the big dune and the machine for as long as they are too far
 * off for their land to be sent. Those two are flat pictures cut into strips. Each strip stands in the direction of the real thing, just
 * short of where the fog begins, so that whatever is really there hides it. Bedrock sees the propellers as blocks that stand still.
 */
final class FlightSight {
	/** How many blocks sixteen units of the propeller's model are. */
	private static final float BLADES = 21;
	/** Degrees a tick, and how much more while the gust swells. */
	private static final double TURN = 1.7, SWELLING = 5.2;
	private static final int DUNE = 4, WINGS = 2;
	/** Where the picture of the dune stands: which slice of it, from where to where across the rail and how high. */
	private static final double DUNE_C = 176, DUNE_FROM = -44, DUNE_TO = 404, DUNE_HIGH = 192;
	/** The same for the machine. */
	private static final double WING = 156, WING_LOW = 5, WING_HIGH = 79;
	/** How high the machine is in the one second in which it flies, and how long that is. */
	private static final double ALOFT = 96;
	static final int SECOND = 22;

	private static final Map<ServerLevel, Map<UUID, FlightSight>> OF = new HashMap<>();

	private final ServerPlayer viewer;
	private final ServerLevel level;
	private final FlightLand land;
	private final ElementHolder holder;
	private final ItemDisplayElement[] props = new ItemDisplayElement[2];
	private final List<ItemDisplayElement> dune = new ArrayList<>(), wings = new ArrayList<>();
	private final boolean[] drawn = new boolean[DUNE + WINGS];
	private Vec3 anchor;
	private int age;
	private boolean turning;
	private long aloftUntil;
	private FlightShadow shadow;

	private FlightSight(ServerPlayer viewer, ServerLevel level, FlightLand land) {
		this.viewer = viewer;
		this.level = level;
		this.land = land;
		this.anchor = viewer.position();
		holder = new ElementHolder() {
			@Override
			public boolean startWatching(ServerGamePacketListenerImpl listener) {
				return listener.getPlayer() == viewer && super.startWatching(listener);
			}
		};
		for (int i = 0; i < DUNE; i++) {
			dune.add(part("far_dune_" + i));
		}
		for (int i = 0; i < WINGS; i++) {
			wings.add(part("far_machine_" + i));
		}
		for (int i = 0; i < 2; i++) {
			props[i] = part("airscrew");
		}
		new ManualAttachment(holder, level, () -> anchor);
		holder.startWatching(viewer.connection);
	}

	private ItemDisplayElement part(String name) {
		return holder.addElement(Displays.viewRange(Displays.skyLit(Displays.item(stack(name), hidden())), 8));
	}

	/** One of the parts from models/item/flight. */
	static ItemStack stack(String name) {
		return stack(name, 0xFFFFFF);
	}

	static ItemStack stack(String name, int rgb) {
		ItemStack stack = new ItemStack(Items.PAPER);
		stack.set(DataComponents.ITEM_MODEL, Ids.of("flight/" + name));
		stack.set(DataComponents.CUSTOM_MODEL_DATA, new CustomModelData(List.of(), List.of(), List.of(), List.of(rgb & 0xFFFFFF)));
		return stack;
	}

	private static Xf hidden() {
		return Xf.identity().scale(0.001f);
	}

	// whose it is

	/** Once a tick for everybody in the copy, those who only look on as well. */
	static void tick(ServerLevel level, FlightLand land, long now, double swell) {
		Map<UUID, FlightSight> all = OF.computeIfAbsent(level, key -> new HashMap<>());
		List<ServerPlayer> people = level.players();
		all.values().removeIf(sight -> {
			boolean gone = sight.land != land || sight.viewer.hasDisconnected() || !people.contains(sight.viewer);
			if (gone) {
				sight.holder.destroy();
			}
			return gone;
		});
		double turned = turned(now);
		for (ServerPlayer player : people) {
			all.computeIfAbsent(player.getUUID(), id -> new FlightSight(player, level, land)).tick(now, turned);
		}
	}

	static void forget() {
		OF.clear();
	}

	static void close(ServerLevel level) {
		Map<UUID, FlightSight> all = OF.remove(level);
		if (all != null) {
			all.values().forEach(sight -> sight.holder.destroy());
		}
	}

	private static FlightSight of(ServerPlayer player) {
		Map<UUID, FlightSight> all = OF.get(player.level());
		return all == null ? null : all.get(player.getUUID());
	}

	/** How far round the propellers are at a time, in degrees: slowly, and faster while the gust swells. */
	static double turned(long time) {
		long rounds = Math.floorDiv(time, (long) OneGust.HEAVE), t = Math.floorMod(time, (long) OneGust.HEAVE);
		// What a swell adds is the sum of its square over its length.
		double x = Math.max(0, t - (OneGust.HEAVE - OneGust.SWELLS)) / (double) OneGust.SWELLS, whole = SWELLING * OneGust.SWELLS / 3;
		return (rounds * (TURN * OneGust.HEAVE + whole) + TURN * t + whole * x * x * x) % 360;
	}

	/** Its shadow is another one for a few seconds. */
	static void bird(ServerPlayer player) {
		FlightSight sight = of(player);
		if (sight != null && sight.shadow == null) {
			sight.shadow = FlightShadow.bird(player, sight.land);
		}
	}

	/** For one second it flies. */
	static void aloft(ServerPlayer player) {
		FlightSight sight = of(player);
		if (sight != null) {
			sight.aloftUntil = sight.level.getGameTime() + SECOND;
			if (sight.shadow == null) {
				sight.shadow = FlightShadow.gone(player, sight.land, SECOND);
			}
		}
	}

	// what is drawn

	/** How far the land has come over to this person by now towards what stands across the rail there from {@code a} to {@code b}. */
	private double sees(Vec3 eye, double c, double a, double b) {
		Vec3 one = land.spot(c, 0, a), other = land.spot(c, 0, b);
		double from = Math.atan2(one.z - eye.z, one.x - eye.x), to = from + Math.IEEEremainder(Math.atan2(other.z - eye.z, other.x - eye.x) - from, Math.PI * 2);
		return Math.max(24, FarView.sent(viewer, Math.min(from, to), Math.max(from, to)));
	}

	private void tick(long now, double turned) {
		if (shadow != null && shadow.tick()) {
			shadow = null;
		}
		boolean moved = viewer.position().distanceToSqr(anchor) > 48 * 48;
		if (moved) {
			anchor = viewer.position();
		}
		if (!Viewers.bedrock(viewer)) {
			if (moved || age % 4 == 0) {
				propellers(turned, moved || !turning ? 0 : 4);
			}
			boolean flies = now < aloftUntil;
			if (moved || age % 10 == 0 || flies || now == aloftUntil) {
				far(moved || flies || now == aloftUntil ? 0 : 10, flies);
			}
		}
		age++;
		holder.tick();
	}

	private void propellers(double turned, int glide) {
		// Only once there is a machine to turn them.
		Vec3 hub = land.spot(33, 37, 0);
		boolean near = level.getChunkSource().chunkMap.isChunkTracked(viewer, (int) Math.floor(hub.x) >> 4, (int) Math.floor(hub.z) >> 4);
		for (int i = 0; i < 2; i++) {
			if (!near) {
				if (turning) {
					Displays.tween(props[i], hidden(), 0);
				}
				continue;
			}
			double[] at = Machine.propeller(i);
			int way = i == 0 ? 1 : -1;
			// They turn against each other, so that neither turns the machine.
			Displays.tween(props[i], Xf.at(land.spot(at[0], at[1] - 1, at[2]).subtract(anchor)).rotZ((float) (way * turned)).scale(way * BLADES, BLADES, BLADES), glide);
		}
		turning = near;
	}

	private void far(int glide, boolean flies) {
		Vec3 eye = viewer.getEyePosition(), m = land.measure(eye);
		for (int i = 0; i < DUNE; i++) {
			double a = DUNE_FROM + (DUNE_TO - DUNE_FROM) * i / DUNE, b = DUNE_FROM + (DUNE_TO - DUNE_FROM) * (i + 1) / DUNE, sees = sees(eye, DUNE_C, a, b);
			boolean seen = Math.abs(m.x - DUNE_C) > 110 && flat(m, DUNE_C, Math.clamp(m.z, a, b)) > sees - 70;
			strip(dune.get(i), i, seen, eye, DUNE_C, a, b, 0, DUNE_HIGH, sees - 9, glide);
		}
		for (int i = 0; i < WINGS; i++) {
			double a = -WING + WING * i, b = a + WING, up = flies ? ALOFT : 0, sees = sees(eye, 0, a, b);
			boolean seen = flies || Math.abs(m.x) > 90 && flat(m, 0, Math.clamp(m.z, a, b)) > sees - 30;
			strip(wings.get(i), DUNE + i, seen, eye, 0, a, b, WING_LOW + up, WING_HIGH + up, flies ? Math.min(sees - 9, 150) : sees - 6, glide);
		}
	}

	private static double flat(Vec3 m, double c, double s) {
		return Math.hypot(m.x - c, m.z - s);
	}

	/** A strip of a picture that stands across the rail, drawn nearer than it is when it is further off than {@code reach}. */
	private void strip(ItemDisplayElement part, int which, boolean seen, Vec3 eye, double c, double from, double to, double low, double high, double reach, int glide) {
		if (!seen) {
			if (drawn[which]) {
				drawn[which] = false;
				Displays.tween(part, hidden(), 0);
			}
			return;
		}
		Vec3 a = land.spot(c, low, from), b = land.spot(c, low, to), up = new Vec3(0, high - low, 0);
		double far = Math.max(Math.hypot(a.x - eye.x, a.z - eye.z), Math.hypot(b.x - eye.x, b.z - eye.z)), k = Math.min(1, reach / far);
		Vec3 corner = eye.add(a.subtract(eye).scale(k)).subtract(anchor);
		Displays.tween(part, Xf.over(corner, b.subtract(a).scale(k), up.scale(k)), drawn[which] ? glide : 0);
		drawn[which] = true;
	}

	/** Somebody cheers. It is two people, and there is nobody. */
	static void cheer(ServerPlayer player, FlightLand land) {
		ServerLevel level = player.level();
		Vec3 m = land.measure(player.position()), one = land.spot(Math.clamp(m.x + 9, FlightLand.RAIL_FROM, FlightLand.RAIL_TO), m.y + 1, -6), other = one.add(3, 0, 2);
		if (one.distanceTo(player.position()) > 40) {
			Vec3 side = player.getLookAngle().multiply(1, 0, 1).normalize();
			one = player.position().add(-side.x * 9 + side.z * 5, 1, -side.z * 9 - side.x * 5);
			other = one.add(2.5, 0, 1.5);
		}
		Vec3 a = one, b = other;
		com.civilcraft.core.Tasks.later(1, () -> Acts.sound(level, a, "entity.villager.celebrate", 1.4, 0.82));
		com.civilcraft.core.Tasks.later(5, () -> Acts.sound(level, b, "entity.villager.celebrate", 1.4, 1.08));
		com.civilcraft.core.Tasks.later(17, () -> Acts.sound(level, b, "entity.villager.celebrate", 1.5, 0.98));
		com.civilcraft.core.Tasks.later(22, () -> Acts.sound(level, a, "entity.villager.celebrate", 1.5, 0.76));
		com.civilcraft.core.Tasks.later(52, () -> Acts.sound(level, a.add(0, 0, 4), "entity.breeze.slide", 1.2, 0.5));
	}
}
