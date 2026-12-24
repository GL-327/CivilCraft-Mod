package com.civilcraft.world.copies.kinds;

import com.civilcraft.bedrock.Platform;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.ability.city.Seat;
import com.civilcraft.vfx.Clickable;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.piece.CrossingRoad;
import com.civilcraft.world.copies.piece.ElephantCastle;
import com.civilcraft.world.structure.SiteLoot;
import eu.pb4.polymer.virtualentity.api.ElementHolder;
import eu.pb4.polymer.virtualentity.api.attachment.ManualAttachment;
import eu.pb4.polymer.virtualentity.api.elements.InteractionElement;
import eu.pb4.polymer.virtualentity.api.elements.TextDisplayElement;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Input;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Whoever is on one of the elephants of E12. They sit on something nobody sees and it goes where their feet would be, so no lost packet and no
 * block that comes late can ever drop them. The keys they press are read here, {@link ElephantCastle} moves them about the castle by the rules
 * they are used to, and they can climb the rope ladder, walk the floors, jump from one castle to the next and step off on to anything the
 * mountain holds out to them. Crouching lets them down the rope.
 */
final class Howdah {
	/** Ticks the seat glides for. It is told where he will be by then, so it does not trail behind him. */
	private static final int GLIDE = Seat.GLIDE;
	/** How near the foot of a rope ladder a jump takes hold of it, and from how far somebody is told so. */
	private static final double REACH = 1.7, TELLS = 7;
	/** How fast somebody comes down the rope who has let go of the rungs. */
	private static final double SLIDES = 0.55;
	/** Where the stores of a castle are opened. */
	private static final Vec3 CHEST = new Vec3(4.6, ElephantCastle.DECK, -1.35);

	private static final class Rider {
		final ServerPlayer player;
		final Entity seat;
		final ElephantCastle.Body body;
		int elephant;
		boolean lets, wasJumping;
		int air;

		Rider(ServerPlayer player, Entity seat, ElephantCastle.Body body, int elephant) {
			this.player = player;
			this.seat = seat;
			this.body = body;
			this.elephant = elephant;
		}
	}

	private final Procession column;
	private final Map<UUID, Rider> riders = new HashMap<>();
	/** What is left in the stores of each castle and which time round it was put there. */
	private final Map<Integer, SimpleContainer> stores = new HashMap<>();
	private final Map<Integer, Integer> filled = new HashMap<>();
	private final Map<UUID, Long> rested = new HashMap<>();
	/** The box in each castle that is near somebody, for a click. */
	private final ElementHolder holder = new ElementHolder();
	private final Map<Integer, InteractionElement> boxes = new HashMap<>();
	private final Map<Integer, TextDisplayElement> names = new HashMap<>();
	private final Vec3 middle;

	Howdah(Procession column) {
		this.column = column;
		this.middle = new Vec3(column.land.x, 0, column.land.z);
		new ManualAttachment(holder, column.level, () -> middle);
	}

	/** Which of them somebody rides, or -1. */
	int castle(ServerPlayer player) {
		Rider rider = riders.get(player.getUUID());
		return rider == null ? -1 : rider.elephant;
	}

	boolean rides(ServerPlayer player) {
		return riders.containsKey(player.getUUID());
	}

	/** Where somebody is on the one they ride: forward, up and to the right. */
	@Nullable Vec3 on(ServerPlayer player) {
		Rider rider = riders.get(player.getUUID());
		return rider == null ? null : new Vec3(rider.body.a, rider.body.h, rider.body.b);
	}

	// on and off

	/** Puts somebody on one of them, with their feet at a place on him. */
	boolean board(ServerPlayer player, int elephant, double a, double h, double b) {
		if (player.isSpectator() || player.isSleeping() || !player.isAlive() || rides(player) || column.now(elephant).whole() < 0.9) {
			return false;
		}
		Vec3 at = seat(elephant, a, h, b, 0);
		Entity seat = Seat.carrier(column.level, at, Platform.isBedrock(player));
		if (seat == null) {
			return false;
		}
		player.stopRiding();
		if (!player.startRiding(seat, true, true)) {
			Seat.drop(seat);
			return false;
		}
		ElephantCastle.Body body = new ElephantCastle.Body(a, h, b);
		riders.put(player.getUUID(), new Rider(player, seat, body, elephant));
		Acts.sound(column.level, player.position(), "item.armor.equip_leather", 1, 0.8);
		Txt.actionBar(player, h < ElephantCastle.DECK - 1 ? "&6You take hold of the rope. &fWalk &7to climb, &fcrouch &7to let go." : "&6You are in the castle. &7Walk about in it. &fCrouch &7to go down.");
		return true;
	}

	/** Where the seat has to be for somebody's feet to be at a place on him, so many ticks from now. */
	private Vec3 seat(int elephant, double a, double h, double b, double ahead) {
		Procession.Place p = column.at(elephant, ahead);
		return p.on(a, h + 0.16 * Math.sin(p.steps() * Math.PI * 4), b);
	}

	private void place(Rider rider, double ahead) {
		Vec3 at = seat(rider.elephant, rider.body.a, rider.body.h, rider.body.b, ahead);
		rider.seat.setPos(at.x, at.y + (rider.seat instanceof Display ? 0.62 : 0.1), at.z);
		rider.seat.setDeltaMovement(Vec3.ZERO);
	}

	/** Lets somebody go at a place in the world. */
	private void leave(Rider rider, Vec3 to, boolean soft) {
		riders.remove(rider.player.getUUID());
		rested.put(rider.player.getUUID(), column.level.getGameTime() + 25);
		ServerPlayer player = rider.player;
		if (player.getVehicle() == rider.seat) {
			player.stopRiding();
		}
		Seat.drop(rider.seat);
		if (player.isAlive() && !player.isRemoved() && player.level() == column.level) {
			if (player.hasDisconnected()) {
				player.setPos(to);
			} else {
				player.teleportTo(to.x, to.y, to.z);
			}
			player.resetFallDistance();
			if (soft) {
				Acts.effect(player, MobEffects.SLOW_FALLING, 9, 1);
			}
		}
	}

	/** The ground beside one of them, where somebody can stand. */
	private Vec3 ground(int elephant, double side) {
		Procession.Place p = column.now(elephant);
		double lane = elephant % 2 == 0 ? Procession.LANE : -Procession.LANE, s = p.s();
		for (double off : new double[] {4.4, 5.4, -4.4, -5.4}) {
			Vec3 at = CrossingRoad.at(s, lane + (side < 0 ? -off : off)).add(column.land.x, 0.1, column.land.z);
			for (double up = 0; up < 3; up += 0.5) {
				if (Seat.fits(anybody(elephant), at.add(0, up, 0))) {
					return at.add(0, up, 0);
				}
			}
		}
		return CrossingRoad.at(s, 0).add(column.land.x, 0.1, column.land.z);
	}

	/** Anybody will do to ask whether there is room for a body. */
	private ServerPlayer anybody(int elephant) {
		for (Rider rider : riders.values()) {
			if (rider.elephant == elephant) {
				return rider.player;
			}
		}
		return column.level.players().getFirst();
	}

	void gone(ServerPlayer player) {
		Rider rider = riders.get(player.getUUID());
		if (rider != null) {
			// Before they are saved, or the seat would come back with them.
			leave(rider, ground(rider.elephant, 1), false);
		}
	}

	void close() {
		for (Rider rider : List.copyOf(riders.values())) {
			leave(rider, ground(rider.elephant, 1), false);
		}
		holder.destroy();
	}

	// every tick

	/** Before the game looks: crouching would take somebody off their seat in the middle of the air, so it is read and put away. */
	void before() {
		for (Rider rider : riders.values()) {
			if (rider.player.isShiftKeyDown()) {
				rider.player.setShiftKeyDown(false);
				if (!rider.lets) {
					lets(rider);
				}
			}
		}
	}

	private void lets(Rider rider) {
		ElephantCastle.Body body = rider.body;
		Procession.Place p = column.now(rider.elephant);
		// Anything of the mountain that is within a step is better than the rope.
		Vec3 here = p.on(body.a, body.h, body.b);
		for (double far : new double[] {0, 1.6, 2.8, 4.0}) {
			for (int side : new int[] {body.b < 0 ? -1 : 1, body.b < 0 ? 1 : -1}) {
				Vec3 at = p.on(body.a, body.h, Math.abs(body.b) > 1 || far == 0 ? body.b + side * far : side * (2.6 + far));
				Vec3 floor = floor(rider.player, at);
				if (floor != null && Math.abs(floor.y - here.y) < 3.2) {
					leave(rider, floor, false);
					return;
				}
			}
		}
		rider.lets = true;
		double side = body.b < 0 ? -1 : 1;
		body.a = ElephantCastle.ROPE;
		body.b = side * ElephantCastle.ROPE_OUT;
		body.h = Math.min(body.h, ElephantCastle.DECK - 0.4);
		Txt.actionBar(rider.player, "&7You let yourself down the rope.");
		Acts.sound(column.level, rider.player.position(), "item.lead.untied", 1.2, 0.6);
	}

	/** The top of whatever is right under a place, if somebody can stand there. */
	private @Nullable Vec3 floor(ServerPlayer player, Vec3 at) {
		for (double down = 0.6; down > -2.6; down -= 0.2) {
			Vec3 feet = at.add(0, down, 0);
			BlockPos under = BlockPos.containing(feet.add(0, -0.25, 0));
			if (!column.level.isLoaded(under)) {
				return null;
			}
			if (!column.level.getBlockState(under).getCollisionShape(column.level, under).isEmpty() && Seat.fits(player, feet)) {
				return feet;
			}
		}
		return null;
	}

	void tick(List<ServerPlayer> people) {
		long time = column.level.getGameTime();
		for (Rider rider : List.copyOf(riders.values())) {
			ServerPlayer player = rider.player;
			if (player.hasDisconnected() || player.isRemoved() || !player.isAlive() || player.level() != column.level) {
				riders.remove(player.getUUID());
				Seat.drop(rider.seat);
				continue;
			}
			if (player.getVehicle() != rider.seat) {
				// Something took them off it: a trip home, a hook, a death.
				boolean near = player.position().distanceTo(column.now(rider.elephant).at()) < 100;
				Vec3 at = player.position();
				leave(rider, at, near);
				continue;
			}
			ride(rider);
		}
		for (ServerPlayer player : people) {
			if (!player.isPassenger() && !player.isSpectator() && player.isAlive() && time > rested.getOrDefault(player.getUUID(), 0L)) {
				meets(player, time);
			}
		}
		if (time % 5 == 0) {
			boxes(people);
		}
		if (time % 200 == 0) {
			rested.values().removeIf(until -> until < time);
		}
		if (!boxes.isEmpty()) {
			move();
			holder.tick();
		}
	}

	private void ride(Rider rider) {
		ServerPlayer player = rider.player;
		ElephantCastle.Body body = rider.body;
		Procession.Place p = column.now(rider.elephant);
		double out = column.out(p.s());
		if (p.s() > out - Procession.THINS - 24 && !rider.lets && p.s() < out) {
			Txt.actionBar(player, column.open() ? "&6He is getting thin. &7There is the inn." : "&6He is getting thin. &7This is as far as he goes.");
			lets(rider);
			if (!riders.containsKey(player.getUUID())) {
				return;
			}
		}
		Vec3 before = p.on(body.a, body.h, body.b);
		if (rider.lets) {
			body.h -= SLIDES;
			body.stands = false;
			if (body.h <= 0.6 || ground(rider, before)) {
				leave(rider, ground(rider.elephant, body.b), false);
				Acts.sound(column.level, player.position(), "block.snow.step", 1.2, 0.8);
				return;
			}
			if (player.tickCount % 6 == 0) {
				Acts.sound(column.level, before, "item.lead.untied", 0.6, 0.8);
			}
		} else {
			Input keys = player.getLastClientInput();
			double ahead = (keys.forward() ? 1 : 0) - (keys.backward() ? 1 : 0), aside = (keys.right() ? 1 : 0) - (keys.left() ? 1 : 0);
			// Nought is south for a head and east for the road.
			double turn = Math.toRadians(player.getYRot() + 90) - p.heading(), along = ahead * Math.cos(turn) - aside * Math.sin(turn), across = ahead * Math.sin(turn) + aside * Math.cos(turn);
			ElephantCastle.step(body, along, across, keys.jump(), player.getXRot() > 38, keys.sprint());
			if (ElephantCastle.foot(body)) {
				leave(rider, ground(rider.elephant, body.b), false);
				Acts.sound(column.level, player.position(), "block.snow.step", 1.2, 0.8);
				return;
			}
			if (!over(rider)) {
				return;
			}
		}
		place(rider, GLIDE);
		player.resetFallDistance();
		// The brazier, the walls and the straw keep the cold out.
		if (body.h > ElephantCastle.DECK - 1) {
			player.setTicksFrozen(Math.max(0, player.getTicksFrozen() - 4));
		}
	}

	private boolean ground(Rider rider, Vec3 at) {
		BlockPos under = BlockPos.containing(at.add(0, -0.2, 0));
		return rider.body.h < 6 && !column.level.getBlockState(under).getCollisionShape(column.level, under).isEmpty();
	}

	/** Somebody who is over the side: on the way to the next castle, on to the mountain or down. False when they are no longer a rider. */
	private boolean over(Rider rider) {
		ElephantCastle.Body body = rider.body;
		if (ElephantCastle.inside(body.a, body.h, body.b) || body.climbs) {
			rider.air = 0;
			return true;
		}
		rider.air++;
		Procession.Place p = column.now(rider.elephant);
		Vec3 here = p.on(body.a, body.h, body.b);
		for (int off : new int[] {1, -1, 2, -2, 3, -3}) {
			int other = Math.floorMod(rider.elephant + off, Procession.COUNT);
			Procession.Place q = column.now(other);
			if (q.whole() < 0.9 || q.at().distanceToSqr(p.at()) > 80 * 80) {
				continue;
			}
			Vec3 on = q.from(here);
			if (ElephantCastle.inside(on.x, on.y, on.z)) {
				double turn = p.heading() - q.heading(), va = body.va * Math.cos(turn) - body.vb * Math.sin(turn), vb = body.va * Math.sin(turn) + body.vb * Math.cos(turn);
				if (ElephantCastle.blocked(on.x, on.y, on.z)) {
					on = ElephantCastle.room(on.x, on.y, on.z);
				}
				body.a = on.x;
				body.h = on.y;
				body.b = on.z;
				body.va = va;
				body.vb = vb;
				rider.elephant = other;
				rider.air = 0;
				Acts.sound(column.level, here, "block.wood.step", 1.4, 0.7);
				return true;
			}
		}
		// A long jump is helped a little, since somebody is told late where they are.
		if (body.vh < 0 && rider.air < 16) {
			body.vh += 0.022;
		}
		Vec3 floor = rider.air > 2 && body.vh < 0.1 ? floor(rider.player, here) : null;
		if (floor != null && floor.y <= here.y + 0.7 && floor.y > here.y - 0.9) {
			leave(rider, floor, false);
			return false;
		}
		if (body.h < ElephantCastle.DECK - 8 || rider.air > 60) {
			// Nobody dies of a step in the wrong direction.
			leave(rider, here, true);
			Txt.actionBar(rider.player, "&7The cloth of your coat fills with air.");
			return false;
		}
		return true;
	}

	/** Somebody who is not on one of them yet: a jump at the rope, a click, or a fall into a castle from higher up. */
	private void meets(ServerPlayer player, long time) {
		Vec3 at = player.position();
		for (int i = 0; i < Procession.COUNT; i++) {
			Procession.Place p = column.now(i);
			if (p.whole() < 0.9 || at.distanceToSqr(p.at()) > 96 * 96) {
				continue;
			}
			Vec3 on = p.from(at);
			if (ElephantCastle.inside(on.x, on.y, on.z) && !player.getAbilities().flying) {
				Vec3 room = ElephantCastle.blocked(on.x, on.y, on.z) ? ElephantCastle.room(on.x, on.y, on.z) : on;
				if (board(player, i, room.x, room.y, room.z)) {
					riders.get(player.getUUID()).body.vh = Math.max(-0.5, player.getDeltaMovement().y);
				}
				return;
			}
			if (on.y > -2.5 && on.y < 6) {
				double far = Math.hypot(on.x - ElephantCastle.ROPE, Math.abs(on.z) - ElephantCastle.ROPE_OUT);
				if (far < REACH && (!player.onGround() || player.getLastClientInput().jump()) && !player.getAbilities().flying) {
					board(player, i, ElephantCastle.ROPE, Math.max(0.7, on.y), Math.signum(on.z == 0 ? 1 : on.z) * ElephantCastle.ROPE_OUT);
					return;
				}
				if (far < TELLS && time % 30 == 0) {
					Txt.actionBar(player, "&7A rope ladder hangs down his side. &fJump &7at it.");
				}
			}
		}
	}

	// the stores

	/** A box to click for every castle somebody is near enough to. */
	private void boxes(List<ServerPlayer> people) {
		for (ServerPlayer player : people) {
			if (!holder.getWatchingPlayers().contains(player.connection)) {
				holder.startWatching(player.connection);
			}
		}
		for (var listener : List.copyOf(holder.getWatchingPlayers())) {
			if (listener.getPlayer().level() != column.level || listener.getPlayer().hasDisconnected()) {
				holder.stopWatching(listener);
			}
		}
		for (int i = 0; i < Procession.COUNT; i++) {
			int each = i;
			Procession.Place p = column.now(i);
			boolean near = p.whole() > 0.9 && riders.values().stream().anyMatch(rider -> column.now(rider.elephant).at().distanceToSqr(p.at()) < 30 * 30);
			if (near && !boxes.containsKey(i)) {
				boxes.put(i, Clickable.attach(holder, 2.0f, 1.5f, (player, attack) -> open(player, each)));
				TextDisplayElement name = Displays.text(Txt.of("&7Stores"), Xf.identity().scale(0.6f));
				name.setBillboardMode(Display.BillboardConstraints.CENTER);
				Displays.viewRange(name, 0.12f);
				names.put(i, holder.addElement(name));
			} else if (!near && boxes.containsKey(i)) {
				holder.removeElement(boxes.remove(i));
				holder.removeElement(names.remove(i));
			}
		}
	}

	private void move() {
		boxes.forEach((i, box) -> {
			Vec3 at = seat(i, CHEST.x, CHEST.y, CHEST.z, 0);
			box.setOverridePos(at);
			names.get(i).setOverridePos(at.add(0, 1.6, 0));
		});
	}

	/** Every castle has stores in it, and each time they come round again somebody has filled them. */
	private void open(ServerPlayer player, int elephant) {
		if (!riders.containsKey(player.getUUID())) {
			return;
		}
		int round = column.round(elephant);
		SimpleContainer box = stores.computeIfAbsent(elephant, i -> new SimpleContainer(27));
		if (!Integer.valueOf(round).equals(filled.get(elephant))) {
			filled.put(elephant, round);
			box.clearContent();
			SiteLoot.fill(box, "crossing_castle", "crossing_castle", column.level.getRandom());
		}
		Acts.sound(column.level, player.position(), "block.chest.open", 0.8, 0.9);
		player.openMenu(new SimpleMenuProvider((id, inventory, who) -> ChestMenu.threeRows(id, inventory, box), Txt.of("&8Stores of number " + (elephant + 1))));
	}
}
