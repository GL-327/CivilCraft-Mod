package com.civilcraft.world.copies.valhalla;

import com.civilcraft.world.copies.piece.SetPiece;
import net.minecraft.core.BlockPos;
import org.jspecify.annotations.Nullable;

/**
 * Where the named spots of the Valhalla hall are in the world. The copy hands its hall over when its land is made and the trials,
 * the podium and the clues look their spots up here by name. Gametests set their own piece.
 */
public final class Zones {
	/** The names the hall must give. Every one is a spot a person can stand on or at. */
	public static final String SUBJECT = "subject", THIN = "thin", POST = "post", PODIUM = "podium", LEAP_EDGE = "leap_edge", LEAP_POOL = "leap_pool",
		WOLF = "wolf", RAVEN = "raven", PAIR = "pair", TABLE = "table", BOWL = "bowl", WELL = "well", DOOR = "door";
	/** The six rune spots round the podium, {@code rune_1} to {@code rune_6}. They warm one by one as stages are done. */
	public static final int RUNES = 6;

	private static volatile @Nullable SetPiece hall;

	private Zones() {
	}

	public static void set(@Nullable SetPiece piece) {
		hall = piece;
	}

	public static @Nullable SetPiece hall() {
		return hall;
	}

	/** A named spot of the hall, or null when the copy has not made it yet or the name is not one. */
	public static @Nullable BlockPos at(String name) {
		SetPiece piece = hall;
		return piece == null ? null : piece.zone(name);
	}

	public static String rune(int stage) {
		return "rune_" + stage;
	}
}
