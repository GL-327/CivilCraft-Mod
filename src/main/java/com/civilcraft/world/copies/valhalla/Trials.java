package com.civilcraft.world.copies.valhalla;

/**
 * The six trials of Valhalla as a state machine with no game types in it. A player is at a stage from 0 (none done) to 6 (all
 * done) and only the next trial counts: an event that belongs to a later trial does nothing. A failed trial costs nothing but a
 * short wait. Times are in ticks and the world side feeds the events.
 */
public final class Trials {
	public static final int COURAGE = 1, MERCY = 2, PATIENCE = 3, STRENGTH = 4, HONESTY = 5, GIVING = 6;
	public static final int COUNT = 6;

	/** The numbers. The world side fills them from the config and tests use their own. */
	public record Params(double leapFall, int mercyTicks, int patienceTicks, int shieldTicks, int shieldGapTicks, int wellLevels, int retryTicks) {
		public static final Params DEFAULT = new Params(20, 800, 1800, 400, 60, 10, 200);
	}

	public enum Kind { NOTHING, PROGRESSED, FAILED }

	/** What an event did. {@code stage} is the trial it was about and {@code reason} is a gentle line for a failure. */
	public record Result(Kind kind, int stage, String reason) {
		static final Result NOTHING = new Result(Kind.NOTHING, 0, "");

		public boolean progressed() {
			return kind == Kind.PROGRESSED;
		}

		public boolean failed() {
			return kind == Kind.FAILED;
		}
	}

	/** One player's file. Plain fields so it saves as it is. */
	public static final class Progress {
		/** Trials done. */
		public int stage;
		/** Ticks counted in the trial that is on. */
		public int counter;
		/** Ticks since the shield last went up, for the shield trial. */
		public int gap;
		/** The wolf has been fed, the purse is in hand. */
		public boolean flag;
		/** Game tick before which a failed trial cannot be tried again. */
		public long retryAt;

		public boolean done() {
			return stage >= COUNT;
		}
	}

	private final Params params;

	public Trials(Params params) {
		this.params = params;
	}

	public Params params() {
		return params;
	}

	/** Whether the trial of that number is the one that counts now. */
	private boolean open(Progress p, int trial, long now) {
		return p.stage == trial - 1 && now >= p.retryAt;
	}

	private Result pass(Progress p, int trial) {
		p.stage = trial;
		p.counter = 0;
		p.gap = 0;
		p.flag = false;
		p.retryAt = 0;
		return new Result(Kind.PROGRESSED, trial, "");
	}

	private Result fail(Progress p, int trial, long now, String reason) {
		p.counter = 0;
		p.gap = 0;
		p.flag = false;
		p.retryAt = now + params.retryTicks;
		return new Result(Kind.FAILED, trial, reason);
	}

	/** They landed in the pool after a fall of {@code fall} blocks. */
	public Result enteredPool(Progress p, long now, double fall) {
		if (!open(p, COURAGE, now)) {
			return Result.NOTHING;
		}
		if (fall < params.leapFall) {
			return fail(p, COURAGE, now, "The water was too close. Go up to the edge and let go.");
		}
		return pass(p, COURAGE);
	}

	/** They fell a long way and hit the floor and not the water. */
	public Result fellElsewhere(Progress p, long now) {
		if (!open(p, COURAGE, now)) {
			return Result.NOTHING;
		}
		return fail(p, COURAGE, now, "You hit the floor. The water was somewhere else. Go up and let go again.");
	}

	/** Cooked meat from the hand to the wolf. */
	public Result fedWolf(Progress p, long now) {
		if (!open(p, MERCY, now) || p.flag) {
			return Result.NOTHING;
		}
		p.flag = true;
		p.counter = 0;
		return Result.NOTHING;
	}

	/** One tick with the fed wolf alive and a player within sight. */
	public Result wolfAliveTick(Progress p, long now) {
		if (!open(p, MERCY, now) || !p.flag) {
			return Result.NOTHING;
		}
		return ++p.counter >= params.mercyTicks ? pass(p, MERCY) : Result.NOTHING;
	}

	/** The wolf died, by anyone's hand, while this player was in the middle of the trial. */
	public Result wolfDied(Progress p, long now) {
		if (!open(p, MERCY, now) || !p.flag) {
			return Result.NOTHING;
		}
		return fail(p, MERCY, now, "It did not last. It will come back. Be gentler.");
	}

	/** One tick near the raven. {@code still} is false when they moved far, struck or used an item. */
	public Result stillTick(Progress p, long now, boolean near, boolean still) {
		if (!open(p, PATIENCE, now)) {
			return Result.NOTHING;
		}
		if (!near) {
			p.counter = 0;
			return Result.NOTHING;
		}
		if (!still) {
			boolean counting = p.counter > 0;
			p.counter = 0;
			return counting ? fail(p, PATIENCE, now, "The raven leaves. It does not like a restless guest.") : Result.NOTHING;
		}
		return ++p.counter >= params.patienceTicks ? pass(p, PATIENCE) : Result.NOTHING;
	}

	/** They hit one of the two fighters. */
	public Result struckFighter(Progress p, long now) {
		if (!open(p, STRENGTH, now)) {
			return Result.NOTHING;
		}
		return fail(p, STRENGTH, now, "The two do not stop for a blow. Hold what you have and keep it up.");
	}

	/** One tick. {@code inMiddle} is whether they stand between the pair and {@code shieldUp} whether the shield is raised. */
	public Result shieldTick(Progress p, long now, boolean inMiddle, boolean shieldUp) {
		if (!open(p, STRENGTH, now)) {
			return Result.NOTHING;
		}
		if (inMiddle && shieldUp) {
			p.gap = 0;
			return ++p.counter >= params.shieldTicks ? pass(p, STRENGTH) : Result.NOTHING;
		}
		if (p.counter <= 0) {
			return Result.NOTHING;
		}
		if (++p.gap > params.shieldGapTicks) {
			return fail(p, STRENGTH, now, "Your arm dropped. Raise it and stand where they pass.");
		}
		return Result.NOTHING;
	}

	/** They picked up the purse. */
	public Result purseTaken(Progress p, long now) {
		if (!open(p, HONESTY, now)) {
			return Result.NOTHING;
		}
		p.flag = true;
		return Result.NOTHING;
	}

	/** They put the purse in the bowl. */
	public Result purseBowled(Progress p, long now) {
		if (!open(p, HONESTY, now) || !p.flag) {
			return Result.NOTHING;
		}
		return pass(p, HONESTY);
	}

	/** They left the hall with the purse. */
	public Result leftHallWithPurse(Progress p, long now) {
		if (!open(p, HONESTY, now) || !p.flag) {
			return Result.NOTHING;
		}
		return fail(p, HONESTY, now, "The purse is ash in your pack. It was not yours to keep.");
	}

	/** Whether the well would take the price from someone with that many levels. */
	public boolean canPay(int levels) {
		return levels >= params.wellLevels;
	}

	/** They used the well holding {@code levels} levels. On a pass the caller takes {@link Params#wellLevels} from them. */
	public Result paidLevels(Progress p, long now, int levels) {
		if (!open(p, GIVING, now)) {
			return Result.NOTHING;
		}
		if (!canPay(levels)) {
			return new Result(Kind.FAILED, GIVING, "The rope is cut and the well wants more than you have. Nothing was taken.");
		}
		return pass(p, GIVING);
	}

	/** Puts them back at {@code stage} for an admin, clearing the rest. */
	public static void set(Progress p, int stage) {
		p.stage = Math.max(0, Math.min(COUNT, stage));
		p.counter = 0;
		p.gap = 0;
		p.flag = false;
		p.retryAt = 0;
	}
}
