package com.civilcraft.mobs;

/** How far away a player sees mob name plates. The constant names are saved in profiles, so they stay as they are. */
public enum NameplateMode {
	CLOSE("Near", 25),
	ALWAYS("Far", 64),
	OFF("Off", 0);

	private final String label;
	private final int radius;

	NameplateMode(String label, int radius) {
		this.label = label;
		this.radius = radius;
	}

	public String label() {
		return label;
	}

	public int radius() {
		return radius;
	}

	public NameplateMode next() {
		return values()[(ordinal() + 1) % values().length];
	}

	/** The radius for a player: Off is none, and a Bedrock player sees at least {@code bedrockRadius}. */
	public int radius(boolean bedrock, int bedrockRadius) {
		return this == OFF ? 0 : bedrock ? Math.max(radius, bedrockRadius) : radius;
	}

	/** {@link #shows(double)} with the wider reach a Bedrock player has. */
	public boolean shows(double distanceSq, boolean bedrock, int bedrockRadius) {
		double reach = radius(bedrock, bedrockRadius);
		return this != OFF && distanceSq <= reach * reach;
	}

	/** A mob shows while it is inside the radius and hides as soon as it is outside. */
	public boolean shows(double distanceSq) {
		return this != OFF && distanceSq <= (double) radius * radius;
	}
}
