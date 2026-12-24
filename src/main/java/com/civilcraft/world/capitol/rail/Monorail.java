package com.civilcraft.world.capitol.rail;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import com.civilcraft.bedrock.Platform;
import com.civilcraft.core.Ids;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.hud.ActionBar;
import com.civilcraft.core.text.Txt;
import com.civilcraft.vfx.Clickable;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.capitol.Capitol;
import eu.pb4.polymer.virtualentity.api.ElementHolder;
import eu.pb4.polymer.virtualentity.api.attachment.ManualAttachment;
import eu.pb4.polymer.virtualentity.api.elements.EntityElement;
import eu.pb4.polymer.virtualentity.api.elements.InteractionElement;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import eu.pb4.polymer.virtualentity.api.elements.TextDisplayElement;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.vehicle.minecart.Minecart;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The trains of the Capitol. Each is three cars drawn with displays that only players near the Capitol are sent, and its place follows from the
 * server's clock, so nothing of it is ever saved. A rider sits on a real entity that is made when they board and gone when they leave. Players on
 * Bedrock see no displays, so for them every car is a pair of minecarts.
 */
public final class Monorail {
	static final int TRAINS = 4;
	private static final int CARS = 3;
	private static final double COUPLED = 9.6;
	private static final double BOGIE = 3;
	private static final int STEP = 2;
	private static final double SEES = 176;
	private static final double LOSES = 208;
	private static final float SCALE = 3;
	/** The floor of a car over the bottom of the beam's top block, and the middle of its model over that floor. */
	private static final double FLOOR = 2;
	private static final double MIDDLE = 1.5;
	private static final double SLIDE = 1.62;
	/** The city's frame has its middle twelve blocks north of the spawn. */
	private static final int NORTH_OF_SPAWN = 12;
	private static final String SEAT = "civilcraft_rail_seat";
	private static final double[][] PLACES = {{3.1, -1.15}, {3.1, 1.15}, {-3.1, -1.15}, {-3.1, 1.15}, {1.9, -1.15}, {1.9, 1.15}, {-1.9, -1.15}, {-1.9, 1.15}};

	private static final class Car {
		final ItemDisplayElement body;
		final ItemDisplayElement[] doors = new ItemDisplayElement[2];
		final InteractionElement[] boxes = new InteractionElement[2];
		final List<EntityElement<Minecart>> carts = new ArrayList<>(2);
		Vec3 pos = Vec3.ZERO;
		double heading;

		Car(ItemDisplayElement body) {
			this.body = body;
		}
	}

	private static final class Train {
		final Car[] cars = new Car[CARS];
		Track.State state = Track.state(0);
		boolean open;
	}

	private record Seat(UUID rider, Entity entity, int train, int car, int place) {
	}

	private static final Map<UUID, Seat> SEATS = new HashMap<>();
	private static @Nullable Fleet fleet;
	private static @Nullable Long held;

	/** Everything that is drawn, made anew when the Capitol moves. */
	private static final class Fleet {
		final ServerLevel level;
		final BlockPos origin;
		final ElementHolder java = new ElementHolder();
		final ElementHolder rock = new ElementHolder();
		final Train[] trains = new Train[TRAINS];
		final List<TextDisplayElement> boards = new ArrayList<>();
		final List<Integer> boardStops = new ArrayList<>();
		/** The two faces of the board of departures over the ticket office. */
		final List<TextDisplayElement> departures = new ArrayList<>();

		Fleet(ServerLevel level, BlockPos origin) {
			this.level = level;
			this.origin = origin;
		}
	}

	private Monorail() {
	}

	public static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(1, () -> tick(server)));
		ServerLifecycleEvents.SERVER_STOPPING.register(server -> {
			for (Seat seat : List.copyOf(SEATS.values())) {
				seat.entity().discard();
			}
			SEATS.clear();
			fleet = null;
			held = null;
		});
		// A seat left behind by a crash has nobody who knows it.
		ServerEntityEvents.ENTITY_LOAD.register((entity, level) -> {
			if (entity.entityTags().contains(SEAT) && SEATS.values().stream().noneMatch(s -> s.entity() == entity)) {
				Tasks.later(1, entity::discard);
			}
		});
		ServerPlayConnectionEvents.DISCONNECT.register((handler, server) -> {
			Seat seat = SEATS.remove(handler.player.getUUID());
			if (seat != null) {
				// Before the player is saved, or the seat would come back with them.
				handler.player.stopRiding();
				seat.entity().discard();
				if (fleet != null) {
					Track.Stop stop = Track.STOPS.get(fleet.trains[seat.train()].state.stop());
					Vec3 at = platform(fleet, stop, stop.doors() < 0 ? -1 : 1);
					handler.player.setPos(at.x, at.y, at.z);
				}
			}
		});
	}

	/** Stops the clock of all trains at a tick of the timetable, for pictures and tests. Null lets them run again. */
	public static void hold(@Nullable Long tick) {
		held = tick;
	}

	private static long clock(ServerLevel level, int train) {
		long now = held != null ? held : level.getGameTime();
		return now + (long) train * Track.ROUND / TRAINS;
	}

	private static void tick(MinecraftServer server) {
		ServerLevel level = server.overworld();
		BlockPos origin = Capitol.railOrigin();
		if (origin == null) {
			close();
			return;
		}
		if (fleet == null || fleet.level != level || !fleet.origin.equals(origin)) {
			close();
			fleet = build(level, origin);
		}
		Fleet f = fleet;
		long time = level.getGameTime();
		if (time % 10 == 0) {
			watch(f);
		}
		boolean seen = !f.java.getWatchingPlayers().isEmpty() || !f.rock.getWatchingPlayers().isEmpty();
		if (!seen && SEATS.isEmpty()) {
			return;
		}
		if (time % STEP == 0) {
			for (int i = 0; i < TRAINS; i++) {
				move(f, i, Track.state(clock(level, i)));
			}
		}
		if (time % 20 == 0) {
			boards(f);
		}
		riders(server, f, time);
		f.java.tick();
		f.rock.tick();
	}

	private static void close() {
		if (fleet == null) {
			return;
		}
		for (Seat seat : List.copyOf(SEATS.values())) {
			seat.entity().discard();
		}
		SEATS.clear();
		fleet.java.destroy();
		fleet.rock.destroy();
		fleet = null;
	}

	private static Fleet build(ServerLevel level, BlockPos origin) {
		Fleet f = new Fleet(level, origin);
		for (int t = 0; t < TRAINS; t++) {
			Train train = f.trains[t] = new Train();
			for (int c = 0; c < CARS; c++) {
				Car car = train.cars[c] = new Car(part(c == 0 ? "cab" : c == 1 ? "car" : "tail"));
				f.java.addElement(car.body);
				for (int d = 0; d < 2; d++) {
					car.doors[d] = part("door");
					f.java.addElement(car.doors[d]);
				}
				int train0 = t;
				int car0 = c;
				car.boxes[0] = Clickable.attach(f.java, 4.4f, 3.4f, (player, attack) -> board(player, train0, car0));
				car.boxes[1] = Clickable.attach(f.rock, 4.4f, 3.4f, (player, attack) -> board(player, train0, car0));
				for (int m = 0; m < 2; m++) {
					EntityElement<Minecart> cart = new EntityElement<>(EntityTypes.MINECART, level);
					car.carts.add(cart);
					f.rock.addElement(cart);
				}
			}
			move(f, t, Track.state(clock(level, t)));
		}
		for (int i = 0; i < Track.STOPS.size(); i++) {
			Track.Stop stop = Track.STOPS.get(i);
			for (int side : stop.doors() == 0 ? new int[] {-1, 1} : new int[] {stop.doors()}) {
				for (ElementHolder holder : List.of(f.java, f.rock)) {
					TextDisplayElement text = Displays.text(Txt.of("&f" + stop.name()), Xf.identity().scale(1.7f));
					text.setBillboardMode(Display.BillboardConstraints.VERTICAL);
					Displays.viewRange(text, 0.8f);
					text.setOverridePos(platform(f, stop, side).add(0, 3.1, 0));
					holder.addElement(text);
					f.boards.add(text);
					f.boardStops.add(i);
				}
			}
		}
		for (boolean west : new boolean[] {true, false}) {
			Capitol.Marker face = Capitol.marker("concourse.departures_" + (west ? "west" : "south"));
			if (face == null) {
				continue;
			}
			// The mark is the cell in front of the board, one to the north or west of its middle.
			for (ElementHolder holder : List.of(f.java, f.rock)) {
				TextDisplayElement text = Displays.fullBright(Displays.text(Txt.of(""), Xf.identity().scale(1.2f)));
				text.setYaw(west ? 90 : 0);
				Vec3 at = Vec3.atLowerCornerOf(face.pos());
				text.setOverridePos(west ? at.add(0.97, -0.7, 0) : at.add(1, -0.7, 0.03));
				holder.addElement(text);
				f.departures.add(text);
			}
		}
		boards(f);
		new ManualAttachment(f.java, level, () -> Vec3.atCenterOf(origin));
		new ManualAttachment(f.rock, level, () -> Vec3.atCenterOf(origin));
		return f;
	}

	private static ItemDisplayElement part(String model) {
		ItemStack stack = new ItemStack(Items.PAPER);
		stack.set(DataComponents.ITEM_MODEL, Ids.of("rail/" + model));
		ItemDisplayElement e = Displays.viewRange(Displays.item(stack, drawn(Xf.identity())), 3.2f);
		e.setTeleportDuration(STEP);
		e.setDisplaySize(12, 6);
		return e;
	}

	/** The game draws every item display turned half round, so the parts are turned back: their fronts look to +z as they were made. */
	private static Xf drawn(Xf xf) {
		return xf.rotY(180).scale(SCALE);
	}

	private static void watch(Fleet f) {
		Vec3 middle = Vec3.atCenterOf(f.origin);
		for (ServerPlayer player : f.level.players()) {
			ElementHolder mine = Platform.isBedrock(player) ? f.rock : f.java;
			double far = Math.hypot(player.getX() - middle.x, player.getZ() - middle.z);
			boolean sees = mine.getWatchingPlayers().contains(player.connection);
			if (!sees && far < SEES) {
				mine.startWatching(player.connection);
			} else if (sees && far > LOSES) {
				mine.stopWatching(player.connection);
			}
		}
		for (ElementHolder holder : List.of(f.java, f.rock)) {
			for (var listener : List.copyOf(holder.getWatchingPlayers())) {
				if (listener.getPlayer().level() != f.level || listener.getPlayer().hasDisconnected()) {
					holder.stopWatching(listener);
				}
			}
		}
	}

	private static Vec3 world(Fleet f, double x, double y, double z) {
		return new Vec3(f.origin.getX() + x + 0.5, f.origin.getY() + y, f.origin.getZ() + z - NORTH_OF_SPAWN + 0.5);
	}

	/** Where somebody stands on the platform of a stop, on one side of the train. */
	private static Vec3 platform(Fleet f, Track.Stop stop, int side) {
		Track.Point p = Track.at(stop.at());
		double out = 3.9 * side;
		return world(f, p.x() - Math.sin(p.heading()) * out, p.y() + FLOOR, p.z() + Math.cos(p.heading()) * out);
	}

	private static void move(Fleet f, int index, Track.State state) {
		Train train = f.trains[index];
		boolean open = state.standing() && state.left() < Track.WAIT - 6 && state.left() > 16;
		Track.Stop stop = Track.STOPS.get(state.stop());
		for (int c = 0; c < CARS; c++) {
			Car car = train.cars[c];
			double s = state.s() + (1 - c) * COUPLED;
			Track.Point a = Track.at(s + BOGIE);
			Track.Point b = Track.at(s - BOGIE);
			double heading = Math.atan2(a.z() - b.z(), a.x() - b.x());
			Vec3 pos = world(f, (a.x() + b.x()) / 2, (a.y() + b.y()) / 2 + FLOOR + MIDDLE, (a.z() + b.z()) / 2);
			car.pos = pos;
			car.heading = heading;
			float yaw = (float) Math.toDegrees(heading) - 90;
			float pitch = (float) -Math.toDegrees(Math.atan2(a.y() - b.y(), 2 * BOGIE));
			// The last car is the first one looking back.
			boolean back = c == CARS - 1;
			turn(car.body, pos, back ? yaw + 180 : yaw, back ? -pitch : pitch);
			turn(car.doors[0], pos, yaw, pitch);
			turn(car.doors[1], pos, yaw + 180, -pitch);
			for (InteractionElement box : car.boxes) {
				box.setOverridePos(pos.subtract(0, MIDDLE - 0.1, 0));
			}
			for (int m = 0; m < 2; m++) {
				EntityElement<Minecart> cart = car.carts.get(m);
				cart.setOverridePos(inside(car, m == 0 ? 2.2 : -2.2, 0).subtract(0, 0.3, 0));
				cart.entity().setYRot(yaw + 90);
			}
			if (open != train.open) {
				for (int d = 0; d < 2; d++) {
					// Door 0 is on the right of the way it goes.
					boolean mine = stop.doors() == 0 || (stop.doors() > 0) == (d == 0);
					float slid = open && mine ? (float) (d == 0 ? SLIDE : -SLIDE) : 0;
					Displays.tween(car.doors[d], drawn(Xf.at(slid == 0 ? 0 : -0.16f, 0, slid)), 12);
				}
			}
		}
		if (open != train.open) {
			sound(f, train.cars[1].pos, open ? SoundEvents.COPPER_DOOR_OPEN : SoundEvents.COPPER_DOOR_CLOSE, 1.4f, 0.8f);
		}
		if (state.standing() && !train.state.standing()) {
			sound(f, train.cars[1].pos, SoundEvents.NOTE_BLOCK_CHIME.value(), 1.6f, 1.19f);
			Tasks.later(5, () -> sound(f, train.cars[1].pos, SoundEvents.NOTE_BLOCK_CHIME.value(), 1.6f, 0.94f));
		}
		train.state = state;
		train.open = open;
	}

	private static void turn(ItemDisplayElement e, Vec3 pos, float yaw, float pitch) {
		e.setOverridePos(pos);
		e.setYaw(yaw);
		e.setPitch(pitch);
	}

	private static void sound(Fleet f, Vec3 at, SoundEvent what, float volume, float pitch) {
		f.level.playSound(null, at.x, at.y, at.z, what, SoundSource.BLOCKS, volume, pitch);
	}

	/** A place in a car at floor height: forward along it and to its right. */
	private static Vec3 inside(Car car, double forward, double right) {
		double cos = Math.cos(car.heading);
		double sin = Math.sin(car.heading);
		return car.pos.add(cos * forward - sin * right, -MIDDLE, sin * forward + cos * right);
	}

	private static void boards(Fleet f) {
		long now = held != null ? held : f.level.getGameTime();
		for (int i = 0; i < f.boards.size(); i++) {
			Track.Stop stop = Track.STOPS.get(f.boardStops.get(i));
			int ticks = Track.next(f.boardStops.get(i), now, TRAINS);
			f.boards.get(i).setText(Txt.of("&b&l" + stop.name() + "\n" + (ticks == 0 ? "&aClick the train to get on" : "&7Next train in &f" + (ticks / 20 + 1) + " s")));
		}
		if (!f.departures.isEmpty()) {
			int half = Track.STOPS.size() / 2;
			var text = Txt.of(platform("LOWER PLATFORM", 0, now) + "\n\n" + platform("UPPER PLATFORM", half, now));
			f.departures.forEach(each -> each.setText(text));
		}
	}

	/** What the board says of one platform of the hall: when its train goes and where it stops before it is back. */
	private static String platform(String name, int first, long now) {
		int ticks = Track.next(first, now, TRAINS);
		StringBuilder text = new StringBuilder("&6&l" + name + "\n" + (ticks == 0 ? "&anow boarding" : "&ein " + (ticks / 20 + 1) + " s"));
		for (int i = first + 1; i < first + Track.STOPS.size() / 2; i++) {
			text.append("\n&f").append(Track.STOPS.get(i).name());
		}
		return text.toString();
	}

	/** Seats somebody in the first train that stands at a platform, for tests. False while none does. */
	public static boolean boardAny(ServerPlayer player) {
		for (int i = 0; fleet != null && i < TRAINS && !SEATS.containsKey(player.getUUID()); i++) {
			if (fleet.trains[i].state.standing()) {
				board(player, i, 1);
			}
		}
		return SEATS.containsKey(player.getUUID());
	}

	private static void board(ServerPlayer player, int index, int carIndex) {
		Fleet f = fleet;
		if (f == null || player.isSpectator() || player.level() != f.level || SEATS.containsKey(player.getUUID())) {
			return;
		}
		Train train = f.trains[index];
		if (!train.state.standing()) {
			ActionBar.flash(player, Txt.of("&eWait until the train stands at a platform."), 40);
			return;
		}
		boolean[] taken = new boolean[PLACES.length];
		for (Seat seat : SEATS.values()) {
			if (seat.train() == index && seat.car() == carIndex) {
				taken[seat.place()] = true;
			}
		}
		Car car = train.cars[carIndex];
		int best = -1;
		double near = Double.MAX_VALUE;
		for (int i = 0; i < PLACES.length; i++) {
			double far = inside(car, PLACES[i][0], PLACES[i][1]).distanceToSqr(player.position());
			if (!taken[i] && far < near) {
				best = i;
				near = far;
			}
		}
		if (best < 0) {
			ActionBar.flash(player, Txt.of("&eThis car is full. Try the next one."), 40);
			return;
		}
		boolean bedrock = Platform.isBedrock(player);
		Entity entity = (bedrock ? EntityTypes.MINECART : EntityTypes.ITEM_DISPLAY).create(f.level, EntitySpawnReason.TRIGGERED);
		if (entity == null) {
			return;
		}
		entity.addTag(SEAT);
		entity.setNoGravity(true);
		entity.setPermanentlyInvulnerable(true);
		if (entity instanceof Display display) {
			display.setPosRotInterpolationDuration(STEP);
		}
		Seat seat = new Seat(player.getUUID(), entity, index, carIndex, best);
		place(car, seat);
		SEATS.put(player.getUUID(), seat);
		f.level.addFreshEntity(entity);
		player.stopRiding();
		if (!player.startRiding(entity, true, true)) {
			SEATS.remove(player.getUUID());
			entity.discard();
			return;
		}
		Track.Stop next = Track.STOPS.get((train.state.stop() + 1) % Track.STOPS.size());
		ActionBar.flash(player, Txt.of("&bNext stop: &f" + next.name() + "&7. Sneak to get off."), 80);
	}

	private static void place(Car car, Seat seat) {
		Vec3 at = inside(car, PLACES[seat.place()][0], PLACES[seat.place()][1]);
		double up = seat.entity() instanceof Minecart ? 0.1 : 0.62;
		seat.entity().setPos(at.x, at.y + up, at.z);
		seat.entity().setDeltaMovement(Vec3.ZERO);
	}

	private static void riders(MinecraftServer server, Fleet f, long time) {
		Iterator<Seat> seats = SEATS.values().iterator();
		while (seats.hasNext()) {
			Seat seat = seats.next();
			ServerPlayer player = server.getPlayerList().getPlayer(seat.rider());
			Train train = f.trains[seat.train()];
			Car car = train.cars[seat.car()];
			if (player == null || player.getVehicle() != seat.entity()) {
				seats.remove();
				seat.entity().discard();
				if (player != null && player.level() == f.level && player.isAlive()) {
					leave(f, player, train, car);
				}
				continue;
			}
			if (time % STEP == 0) {
				place(car, seat);
			}
			Track.Stop stop = Track.STOPS.get(train.state.stop());
			if (train.state.standing() && train.state.left() / STEP == (Track.WAIT - 4) / STEP) {
				ActionBar.flash(player, Txt.of("&b" + stop.name() + "&7. Sneak to get off here."), 60);
			} else if (!train.state.standing() && train.state.left() > 60 && time % 60 == 0) {
				ActionBar.flash(player, Txt.of("&bNext stop: &f" + stop.name()), 70);
			}
			if (!train.state.standing() && time % 24 == 0) {
				player.playSound(SoundEvents.MINECART_INSIDE, 0.12f, 1.5f);
			}
		}
	}

	/** Puts somebody who got up onto the platform, or lets them float down when the train was on its way. */
	private static void leave(Fleet f, ServerPlayer player, Train train, Car car) {
		if (!train.state.standing()) {
			player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 240, 0, false, false));
			return;
		}
		int side = Track.STOPS.get(train.state.stop()).doors();
		if (side == 0) {
			Vec3 look = player.getLookAngle();
			side = -Math.sin(car.heading) * look.x + Math.cos(car.heading) * look.z >= 0 ? 1 : -1;
		}
		Vec3 at = inside(car, 0, 3.7 * side);
		player.teleportTo(at.x, at.y + 0.05, at.z);
	}
}
