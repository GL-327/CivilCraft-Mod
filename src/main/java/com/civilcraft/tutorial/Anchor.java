package com.civilcraft.tutorial;

import org.jspecify.annotations.Nullable;

/**
 * A place a step points at, by name. The name is looked up while the game runs, so a Capitol that is redrawn or a copy that is
 * added later needs no change here. When the name cannot be found the step uses its fallback and then the Capitol's centre.
 */
record Anchor(Kind kind, String name) {
	enum Kind {
		/** The step points at nothing. */
		NONE,
		/** The nearest station of a type, by its type id. */
		STATION,
		/** A named mark of a Capitol piece, written {@code piece.mark}, such as {@code practice_yard.fight_centre}. */
		MARKER,
		/** A copy by its number. */
		COPY
	}

	static final Anchor NONE = new Anchor(Kind.NONE, "");

	/** A position on its own, so that this needs no running game. */
	record Pos(double x, double y, double z) {
		double flatDistance(Pos other) {
			double dx = x - other.x;
			double dz = z - other.z;
			return Math.sqrt(dx * dx + dz * dz);
		}

		/** Close across the ground and within a few blocks up or down. A place with no height of its own, marked NaN, is close at any height. */
		boolean near(Pos other, double radius) {
			boolean level = Double.isNaN(y) || Double.isNaN(other.y) || Math.abs(y - other.y) <= 6;
			return flatDistance(other) <= radius && level;
		}
	}

	/** Where the names come from while the game runs. Each answers null for a name it does not know. */
	interface Places {
		@Nullable Pos station(String type);

		@Nullable Pos marker(String name);

		@Nullable Pos copy(String number);

		Pos capitol();
	}

	/** {@code found} is false when neither name was there and the position is a stand-in. {@code pos} is null only for a step with no anchor. */
	record Resolved(@Nullable Pos pos, boolean found) {
	}

	static Anchor station(String type) {
		return new Anchor(Kind.STATION, type);
	}

	static Anchor marker(String name) {
		return new Anchor(Kind.MARKER, name);
	}

	static Anchor copy(String number) {
		return new Anchor(Kind.COPY, number);
	}

	boolean none() {
		return kind == Kind.NONE;
	}

	@Nullable Pos find(Places places) {
		return switch (kind) {
			case NONE -> null;
			case STATION -> places.station(name);
			case MARKER -> places.marker(name);
			case COPY -> places.copy(name);
		};
	}

	/** The anchor if it exists, else the fallback, else the middle of the Capitol. */
	static Resolved resolve(Anchor primary, Anchor fallback, Places places) {
		if (primary.none()) {
			return new Resolved(null, true);
		}
		Pos found = primary.find(places);
		if (found != null) {
			return new Resolved(found, true);
		}
		Pos second = fallback.find(places);
		return second != null ? new Resolved(second, true) : new Resolved(places.capitol(), false);
	}
}
