package com.civilcraft.fishing;

import com.civilcraft.fishing.Fish.Group;
import com.civilcraft.items.Rarity;

/** The numbers behind fish traps: how often they fill, how much they hold and what they can catch. Plain maths. */
public final class TrapRules {
	/** The two traps. */
	public enum Kind {
		REED("reed_trap", "Reed Trap", 20 * 60_000L, 12, Rarity.UNCOMMON),
		WIRE("wire_trap", "Wire Trap", 12 * 60_000L, 24, Rarity.RARE);

		public final String itemId;
		public final String label;
		public final long intervalMs;
		public final int capacity;
		public final Rarity best;

		Kind(String itemId, String label, long intervalMs, int capacity, Rarity best) {
			this.itemId = itemId;
			this.label = label;
			this.intervalMs = intervalMs;
			this.capacity = capacity;
			this.best = best;
		}

		public static Kind byItem(String itemId) {
			for (Kind kind : values()) {
				if (kind.itemId.equals(itemId)) {
					return kind;
				}
			}
			return null;
		}
	}

	/** Traps one player may have out at a time. */
	public static final int MAX_PER_PLAYER = 4;

	private TrapRules() {
	}

	/** Fish made while nobody looked: one per interval, never past what the trap holds. */
	public static int made(Kind kind, long elapsedMs, int stored) {
		if (elapsedMs <= 0) {
			return 0;
		}
		return (int) Math.max(0, Math.min(kind.capacity - stored, elapsedMs / kind.intervalMs));
	}

	/** Where the count starts next time: part way through an interval, or from now when the trap is full. */
	public static long nextStart(Kind kind, long startMs, long nowMs, int made, int storedAfter) {
		return storedAfter >= kind.capacity ? nowMs : startMs + made * kind.intervalMs;
	}

	/** Whether this trap can take this species: plain catches the water gives, never the odd ones that need warp or a storm. */
	public static boolean takes(Kind kind, Fish fish) {
		return fish.custom() && fish.rarity.ordinal() <= kind.best.ordinal() && fish.group != Group.ODD && fish.needsSky() == null;
	}

	/** The most fish an hour of the trap can bring, and so the most it can add to a day. */
	public static double perHour(Kind kind) {
		return 3_600_000.0 / kind.intervalMs;
	}
}
