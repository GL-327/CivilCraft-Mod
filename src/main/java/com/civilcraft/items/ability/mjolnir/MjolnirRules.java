package com.civilcraft.items.ability.mjolnir;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * The rules of Mjolnir with nothing of the world in them: who may use it, the storm charge that flight spends, how a flight
 * steers, what it takes to be hurt while holding it and the one-per-world state machine. Times are milliseconds from the
 * caller's clock, positions are plain numbers.
 */
public final class MjolnirRules {
	/** What the saved record says about the one hammer. */
	public enum Where {
		PODIUM, HELD, DROPPED, CONTAINER
	}

	/** What to do with a hammer somebody has found. */
	public enum Verdict {
		/** It is the registered one, at the place the record says. */
		KEEP,
		/** A copy, or one that has been replaced. Take it away. */
		REMOVE,
		/** Stamped as a creative testing copy. It never counts and goes when its owner leaves creative. */
		TESTING
	}

	/** Why the hammer went back to the podium, for the log. */
	public enum Loss {
		LAVA, FIRE, CACTUS, VOID, DESPAWN, DESTROYED, GONE_MISSING, AWAY_TOO_LONG, ADMIN
	}

	/** The kinds of damage a holder is protected from, and everything else. */
	public enum Cause {
		LIGHTNING, FIRE, EXPLOSION, FALL, OTHER
	}

	public static final long DAY_MS = 24L * 60 * 60 * 1000;

	private MjolnirRules() {
	}

	// Worthiness

	/** Creative players may always. Everybody else needs the flag from the Valhalla trials or an admin. */
	public static boolean worthy(boolean flagged, boolean creative) {
		return flagged || creative;
	}

	// Storm charge

	/**
	 * The charge one tick later. Flying spends {@code drain}; the rest refills at {@code refill}, times {@code rainFactor} in rain
	 * and times {@code thunderFactor} in thunder. It stays between 0 and {@code max}.
	 */
	public static double charge(double charge, double max, boolean flying, boolean rain, boolean thunder, double drain, double refill,
		double rainFactor, double thunderFactor) {
		double next = flying ? charge - drain : charge + refill * (thunder ? thunderFactor : rain ? rainFactor : 1);
		return Math.clamp(next, 0, max);
	}

	/** A flight starts only with this much of the meter, so one tap does not cost it all for a single hop. */
	public static boolean canSpin(double charge, double max, double minShare) {
		return charge >= max * minShare;
	}

	// Flight

	/**
	 * Blocks a tick. It starts slow, picks up over {@code rampTicks} and never passes {@code top}. A weaker charge flies slower
	 * (down to 60% of the speed at an empty meter), so the last of it is a glide.
	 */
	public static double flightSpeed(int age, int rampTicks, double start, double top, double chargeShare) {
		double ramp = Math.clamp((double) age / Math.max(1, rampTicks), 0, 1);
		double speed = start + (top - start) * ramp * ramp;
		return Math.min(top, speed * (0.6 + 0.4 * Math.clamp(chargeShare, 0, 1)));
	}

	/**
	 * The new heading: the old one turned toward the way the player looks by at most {@code maxTurnDegrees}, so a flight
	 * follows the eyes but cannot snap round. Both are unit vectors as {x, y, z}.
	 */
	public static double[] steer(double[] heading, double[] look, double maxTurnDegrees) {
		double dot = Math.clamp(heading[0] * look[0] + heading[1] * look[1] + heading[2] * look[2], -1, 1);
		double angle = Math.toDegrees(Math.acos(dot));
		if (angle <= maxTurnDegrees || angle < 1e-6) {
			return new double[] {look[0], look[1], look[2]};
		}
		if (dot < -0.9999) {
			// Looking straight back: turn upward rather than stall on the line between the two.
			double turn = Math.toRadians(maxTurnDegrees);
			double flat = Math.hypot(heading[0], heading[2]);
			double cos = Math.cos(turn);
			double scale = flat < 1e-6 ? 0 : cos / flat;
			return new double[] {heading[0] * scale, Math.sin(turn), heading[2] * scale};
		}
		// A turn along the great circle, so the angle moved is the one asked for.
		double theta = Math.acos(dot);
		double from = Math.sin(theta - Math.toRadians(maxTurnDegrees)) / Math.sin(theta);
		double to = Math.sin(Math.toRadians(maxTurnDegrees)) / Math.sin(theta);
		return new double[] {heading[0] * from + look[0] * to, heading[1] * from + look[1] * to, heading[2] * from + look[2] * to};
	}

	// Might

	/** What the wielder takes of a hit: lightning, fire, explosions and falls are cut hard, the rest a little. */
	public static double damageTaken(Cause cause, double hard, double soft) {
		return switch (cause) {
			case LIGHTNING, FIRE, EXPLOSION, FALL -> 1 - Math.clamp(hard, 0, 1);
			case OTHER -> 1 - Math.clamp(soft, 0, 1);
		};
	}

	/** Damage of the {@code n}th jump of a chain (the first target is jump 0 and takes the full blow). */
	public static double chainDamage(double blow, int jump, double falloff) {
		return blow * Math.pow(Math.clamp(falloff, 0, 1), jump);
	}

	/** Seconds of the cooldown left of a call to the weather, in whole seconds, 0 when it may be called. */
	public static long weatherWaitSeconds(long now, long lastCall, long cooldownMs) {
		return Math.max(0, (lastCall + cooldownMs - now + 999) / 1000);
	}

	/**
	 * Where a storm call strikes: {@code count} spots on rings around the centre, none nearer than a block to another, laid out
	 * from {@code seed} so a test can check them. Each is {dx, dz}.
	 */
	public static List<double[]> strikeSpots(int count, double radius, long seed) {
		java.util.Random random = new java.util.Random(seed);
		List<double[]> spots = new ArrayList<>();
		int tries = 0;
		while (spots.size() < count && tries++ < count * 30) {
			double angle = random.nextDouble() * Math.PI * 2;
			double reach = radius * Math.sqrt(random.nextDouble());
			double[] spot = {Math.cos(angle) * reach, Math.sin(angle) * reach};
			boolean apart = true;
			for (double[] other : spots) {
				apart &= Math.hypot(other[0] - spot[0], other[1] - spot[1]) >= 2;
			}
			if (apart) {
				spots.add(spot);
			}
		}
		return spots;
	}

	// The one hammer

	/** Everything saved about the hammer. Plain fields so it can be written as JSON. */
	public static final class State {
		public Where where = Where.PODIUM;
		/** The id the one real stack carries. A new one is made every time the hammer goes back to the podium. */
		public String id = "";
		/** Who holds it, which dropped item or container has it. Blank when that is not known. */
		public String key = "";
		public String dimension = "";
		public double x, y, z;
		public String lastHolder = "";
		public String lastHolderName = "";
		/** The last time it was known to be where it is. */
		public long seenAt;
		public long weatherAt;
		/** Where the podium stands. {@code podiumDimension} is blank until an admin or the Valhalla copy sets one. */
		public String podiumDimension = "";
		public int podiumX, podiumY, podiumZ;
		/** Players the Valhalla trials or an admin made worthy. */
		public Set<String> worthy = new HashSet<>();

		public boolean isWorthy(String player) {
			return worthy.contains(player);
		}

		/** Whether anything was changed. */
		public boolean setWorthy(String player, boolean on) {
			return on ? worthy.add(player) : worthy.remove(player);
		}

		public boolean registered() {
			return id != null && !id.isBlank();
		}

		/** The first hammer of a world. It is on the podium with its own id. */
		public void ensure(String freshId, long now) {
			if (!registered()) {
				id = freshId;
				where = Where.PODIUM;
				key = "";
				seenAt = now;
			}
		}

		/**
		 * Judges a hammer that somebody found: in an inventory, in a container, in a frame, on the ground. {@code place} says
		 * which, and {@code key} who or what has it. A testing copy is judged first and never touches the record. A stack with
		 * the wrong id, or none, is a copy. The right id at the recorded place is the one. The right id somewhere else is a copy,
		 * unless the record has no key for that kind of place yet, which a container opening can fill in.
		 */
		public Verdict see(String stackId, boolean testing, Where place, String foundKey) {
			if (testing) {
				return Verdict.TESTING;
			}
			if (!registered() || stackId == null || !stackId.equals(id)) {
				return Verdict.REMOVE;
			}
			if (place == Where.PODIUM) {
				// Nothing legitimate is a stack while it stands on the podium.
				return Verdict.REMOVE;
			}
			if (where != place) {
				return Verdict.REMOVE;
			}
			if (key == null || key.isBlank()) {
				key = foundKey;
			} else if (!key.equals(foundKey)) {
				return Verdict.REMOVE;
			}
			return Verdict.KEEP;
		}

		/** A player lifted it from the podium, the ground or a container. */
		public void heldBy(String uuid, String name, long now) {
			where = Where.HELD;
			key = uuid;
			lastHolder = uuid;
			lastHolderName = name;
			seenAt = now;
		}

		/** The holder or the world put the stack on the ground as the item entity {@code entity}. */
		public void droppedAs(String entity, String dim, double px, double py, double pz, long now) {
			where = Where.DROPPED;
			key = entity;
			dimension = dim;
			x = px;
			y = py;
			z = pz;
			seenAt = now;
		}

		/** It is in a chest, barrel, shulker box, frame or ender chest. A blank key lets the first sighting name it. */
		public void storedIn(String container, long now) {
			where = Where.CONTAINER;
			key = container == null ? "" : container;
			seenAt = now;
		}

		/** It is known to be where it is, so the days away start again. */
		public void touch(long now) {
			seenAt = now;
		}

		/**
		 * It was lost or sent back. It stands on the podium again under a new id, so every stack that is still around with the
		 * old one is a copy from this moment on. Returns the id.
		 */
		public String backToPodium(String freshId, long now) {
			id = freshId;
			where = Where.PODIUM;
			key = "";
			seenAt = now;
			return id;
		}

		/** Whether it has been away from the podium longer than {@code days} without being known to be anywhere. */
		public boolean awayTooLong(long now, double days) {
			return where != Where.PODIUM && days > 0 && now - seenAt > days * DAY_MS;
		}

		/** Whether it may be lifted from the podium by this player. */
		public boolean mayLift(boolean flagged, boolean creative) {
			return where == Where.PODIUM && worthy(flagged, creative);
		}
	}

	/** Keeps a testing copy apart: the stamp is the id of the player it was made for. */
	public static boolean testingCopyValid(String stamp, String ownerNow, boolean ownerCreative, boolean ownerOnline) {
		return stamp != null && !stamp.isBlank() && stamp.equals(ownerNow) && ownerCreative && ownerOnline;
	}
}
