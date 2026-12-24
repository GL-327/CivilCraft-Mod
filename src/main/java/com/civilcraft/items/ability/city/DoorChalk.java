package com.civilcraft.items.ability.city;

import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Door Chalk: two drawings on two walls that are one way for a minute. */
final class DoorChalk extends Act {
	/** How long somebody who came out has to wait before a door takes them again. */
	private static final int AGAIN = 14;
	private static final int SOON = 200;

	private final DoorPair pair = new DoorPair();
	private final ChalkDoor first;
	private final Map<UUID, Integer> through = new HashMap<>();
	private @Nullable ChalkDoor second;
	private int opens = -1;

	private DoorChalk(ServerPlayer owner, DoorSpot spot) {
		super(owner);
		first = new ChalkDoor(spot);
	}

	static boolean draw(AbilityUse use) {
		ServerPlayer player = use.player();
		DoorChalk mine = Act.of(player, DoorChalk.class);
		if (mine != null && (mine.age() < 10 || mine.second != null && !mine.pair.isOpen())) {
			// The button is still held, or the chalk is still busy.
			return false;
		}
		DoorSpot.Search found = DoorSpot.pointedAt(player);
		DoorSpot spot = found.spot();
		if (spot == null) {
			return City.refuse(player, found.problem());
		}
		for (DoorChalk act : Act.all(DoorChalk.class)) {
			if (act.covers(spot)) {
				return City.refuse(player, "There is a door on that wall already.");
			}
		}
		if (mine == null || mine.pair.isOpen()) {
			if (mine != null) {
				mine.finish(false);
			}
			new DoorChalk(player, spot).begin();
			City.tell(player, "&fDraw the second door within a minute, up to 96 blocks away.");
			return true;
		}
		double distance = mine.first.spot.foot().distanceTo(spot.foot());
		return switch (mine.pair.second(mine.age(), distance)) {
			case YES -> mine.join(spot);
			case TOO_FAR -> City.refuse(player, "The first door is " + Math.round(distance) + " blocks away. The chalk reaches 96.");
			case TOO_NEAR -> City.refuse(player, "That is too close to the first door.");
			case LATE -> false;
		};
	}

	private boolean join(DoorSpot spot) {
		second = new ChalkDoor(spot);
		opens = age() + second.drawn() + 4;
		return true;
	}

	private boolean covers(DoorSpot spot) {
		return same(first, spot) || second != null && same(second, spot);
	}

	private static boolean same(ChalkDoor door, DoorSpot spot) {
		return door.spot.level() == spot.level() && door.spot.front() == spot.front() && door.spot.foot().distanceToSqr(spot.foot()) < 1.5 * 1.5;
	}

	@Override
	protected boolean step(int age) {
		if (second != null && age == opens) {
			pair.open(age);
			first.open();
			second.open();
		}
		int left = pair.left(age);
		if (left <= 0) {
			return second != null && !pair.isOpen();
		}
		if (age % 20 == 0) {
			if (age > 60) {
				first.refresh();
				if (second != null) {
					second.refresh();
				}
			}
			if (left <= SOON && (pair.isOpen() || second == null)) {
				City.tell(owner, (pair.isOpen() ? "&fThe doors shut in &e" : "&fThe chalk wears off in &e") + left / 20 + "s");
			}
		}
		if (pair.isOpen()) {
			for (ServerPlayer player : List.copyOf(level.players())) {
				walk(player, age);
			}
		}
		return true;
	}

	private void walk(ServerPlayer player, int age) {
		if (second == null || player.isSpectator() || player.isPassenger() || !player.isAlive() || age - through.getOrDefault(player.getUUID(), -AGAIN) < AGAIN) {
			return;
		}
		boolean in = first.spot.enteredBy(player);
		if (!in && !second.spot.enteredBy(player)) {
			return;
		}
		ChalkDoor from = in ? first : second, to = in ? second : first;
		through.put(player.getUUID(), age);
		if (!to.spot.clearFor(player)) {
			City.refuse(player, "Something stands in front of the other door.");
			return;
		}
		from.ripple();
		Vec3 out = to.spot.exit();
		float yaw = DoorPair.turned(player.getYRot(), from.spot.front().toYRot(), to.spot.front().toYRot());
		player.teleportTo(level, out.x, out.y, out.z, Set.of(), yaw, player.getXRot(), true);
		player.resetFallDistance();
		player.setDeltaMovement(to.spot.front().getUnitVec3().scale(0.22));
		player.connection.send(new ClientboundSetEntityMotionPacket(player));
		to.ripple();
	}

	@Override
	protected void end(boolean cut) {
		first.wipe();
		if (second != null) {
			second.wipe();
		}
		if (!cut && age() >= DoorPair.WAIT) {
			City.tell(owner, pair.isOpen() ? "&7The doors have shut." : "&7The chalk has worn off.");
		}
	}
}
