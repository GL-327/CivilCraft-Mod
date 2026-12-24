package com.civilcraft.tutorial;

/**
 * One thing to do. {@code says} is the line in chat and {@code hint} is the short form for the sidebar and the line over the hotbar.
 * {@code {name}} in a line is the player's name, {@code {prize}} is what they bought and {@code {issue}} is what to do about a fault.
 * The marks for a button or a click are those of {@link Words}.
 */
record Step(String id, String says, String hint, Anchor anchor, Anchor fallback, Done done, Place place, Effect enter, Effect leave,
	boolean optional) {
	enum Place {
		CAPITOL,
		COPY
	}

	/** Something the game does as a step begins or ends. */
	enum Effect {
		NONE,
		/** The practice coins go into the pocket and the prize is chosen. */
		COINS,
		ENCHANT_DEMO,
		GEAR_DEMO,
		/** The broken doorway shows. */
		DOOR,
		BOSS,
		HOME
	}

	/** A step that has to wait for a station gives up when the station is missing, so a Capitol without it does not hold anyone. */
	static final int MISSING_TICKS = 240;

	/** Whether the step is over. {@code anchored} is false when the anchor could not be found. */
	boolean met(double distance, boolean tapped, java.util.Set<String> signals, long onStep, boolean anchored) {
		if (optional && !anchored && onStep >= MISSING_TICKS) {
			return true;
		}
		return done.met(distance, tapped, signals, onStep);
	}

	static Builder of(String id, String says, String hint) {
		return new Builder(id, says, hint);
	}

	static final class Builder {
		private final String id;
		private final String says;
		private final String hint;
		private Anchor anchor = Anchor.NONE;
		private Anchor fallback = Anchor.NONE;
		private Done done = Done.ack();
		private Place place = Place.CAPITOL;
		private Effect enter = Effect.NONE;
		private Effect leave = Effect.NONE;
		private boolean optional;

		private Builder(String id, String says, String hint) {
			this.id = id;
			this.says = says;
			this.hint = hint;
		}

		Builder at(Anchor anchor) {
			this.anchor = anchor;
			return this;
		}

		Builder at(Anchor anchor, Anchor fallback) {
			this.anchor = anchor;
			this.fallback = fallback;
			return this;
		}

		Builder until(Done done) {
			this.done = done;
			return this;
		}

		Builder inCopy() {
			this.place = Place.COPY;
			return this;
		}

		Builder onEnter(Effect effect) {
			this.enter = effect;
			return this;
		}

		Builder onLeave(Effect effect) {
			this.leave = effect;
			return this;
		}

		Builder optional() {
			this.optional = true;
			return this;
		}

		Step build() {
			return new Step(id, says, hint, anchor, fallback, done, place, enter, leave, optional);
		}
	}
}
