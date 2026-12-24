package com.civilcraft.world.copies.piece;

import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Noise;
import eu.pb4.polymer.virtualentity.api.elements.TextDisplayElement;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.IntFunction;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;

/**
 * What is inside the pyramid of F11. The masons' door in the south side leads into a long street of stores, most of them sealed. At its end
 * a hall turns people round: a low passage climbs north, the great gallery climbs back south over it, and at the top of that, behind three
 * raised slabs, is the chamber with the level. On the north side is the door that was finished, with the great beams over it, and behind it
 * a way down to a chamber nobody finished.
 *
 * <p>Places are {@code a} blocks east and {@code b} blocks south of the middle and {@code h} over the desert. A floor at {@code h} is walked
 * on at {@code h + 1}.
 */
public final class PyramidInside {
	/** The street of stores: where it begins and ends, and half its width. */
	public static final int DOOR = Pyramid.HALF - 1;
	public static final int STREET_END = 62;
	public static final int STREET = 4;
	/** The sealed stores: how many there are, where the first pair is and how far it is to the next one. */
	public static final int STORES = 24;
	static final int FIRST_STORE = 440;
	static final int STORE_STEP = 28;
	/** A store: how far in it begins, how deep it is, half its width and how high. */
	static final int STORE_FROM = 8, STORE_DEEP = 13, STORE_HALF = 4, STORE_HIGH = 6;
	/** The two shafts between the street and the field on top: up through water on the west side, down through air on the east. */
	public static final int WELL = 286;
	static final int WELL_A = 14;
	/** The hall at the end of the street. */
	static final int HALL_FROM = 26, HALL_WIDE = 17, HALL_HIGH = 15, LADDER_A = HALL_WIDE - 2, LADDER_B = HALL_FROM + 3;
	/** The passage that climbs north and the landing it comes out on. */
	static final int UP_A = -12, LANDING = 96, LANDING_B = HALL_FROM - 2 * LANDING;
	/** The great gallery: where it begins, how long it is and how high its floor is at the top. */
	static final int GALLERY = LANDING_B, GALLERY_LONG = 180, STEP = LANDING + GALLERY_LONG / 2;
	/** The chamber of the level. */
	public static final int LEVEL_H = STEP, LEVEL_FROM = 31, LEVEL_TO = 53, LEVEL_WIDE = 22, LEVEL_HIGH = 24;
	public static final int LEVEL_B = (LEVEL_FROM + LEVEL_TO) / 2;
	/** The stair from the top of the gallery to the field. */
	static final int STAIR_A = 32, STAIR_B = 42;
	/** The second chamber, right under where the tip would be. */
	static final int SECOND_WIDE = 12, SECOND_DEEP = 11;
	/** The chamber nobody finished and the finished door in the north side. */
	static final int LOWER = -38, NORTH_H = 24, NORTH_B = -474;

	/** Lays the part of a room that is in one column. */
	@FunctionalInterface
	private interface Lay {
		void at(Column c, int a, int b);
	}

	private record Room(int a0, int b0, int a1, int b1, Lay lay) {
	}

	private static volatile IntFunction<Component> words = store -> null;
	private final Pyramid pyramid;
	private final Pyramid.Palette p;
	private final int base;
	private final Map<Long, List<Room>> rooms = new HashMap<>();
	private final BlockState air = Blocks.AIR.defaultBlockState(), bright = Blk.of("light[level=15]"), glow = Blk.of("light[level=13]"), dim = Blk.of("light[level=9]"), candle = Blk.of("candle[candles=3,lit=true]"), lone = Blk.of("candle[candles=1,lit=true]"),
		lantern = Blk.of("lantern"), hanging = Blk.of("lantern[hanging=true]"), beamX = Blk.of("stripped_oak_log[axis=x]"), beamZ = Blk.of("stripped_oak_log[axis=z]"), post = Blk.of("stripped_oak_log"),
		plank = Blk.of("oak_planks"), step = Blk.of("smooth_quartz_slab"), full = Blk.of("smooth_quartz"), roughStep = Blk.of("sandstone_slab"), granite = Blk.of("polished_granite"),
		raw = Blk.of("granite"), dark = Blk.of("polished_blackstone"), soul = Blk.of("soul_sand"), bubbles = Blk.of("bubble_column[drag=false]"), water = Blk.of("water"),
		gate = Blk.of("oak_fence_gate[facing=east,open=true]"), ladder = Blk.of("ladder[facing=east]"),
		barrel = Blk.of("barrel[facing=up]"), pot = Blk.of("decorated_pot"), basket = Blk.of("composter"), sand, flight;

	PyramidInside(Pyramid pyramid, Pyramid.Palette palette) {
		this.pyramid = pyramid;
		this.p = palette;
		this.base = pyramid.base;
		this.sand = palette.sand();
		this.flight = palette.stair().setValue(StairBlock.FACING, Direction.SOUTH);
		street();
		stores();
		shafts();
		hall();
		climb();
		gallery();
		levelChamber();
		masonsStair();
		second();
		north();
		lower();
	}

	private void room(int a0, int b0, int a1, int b1, Lay lay) {
		Room room = new Room(Math.min(a0, a1), Math.min(b0, b1), Math.max(a0, a1), Math.max(b0, b1), lay);
		for (int i = room.a0 >> 4; i <= room.a1 >> 4; i++) {
			for (int j = room.b0 >> 4; j <= room.b1 >> 4; j++) {
				rooms.computeIfAbsent(key(i, j), k -> new ArrayList<>()).add(room);
			}
		}
	}

	private static long key(int i, int j) {
		return (long) i << 32 | j & 0xffffffffL;
	}

	/** Cuts everything that is in a column out of the stone, in the order it was written down. */
	void lay(Column c, int a, int b) {
		List<Room> here = rooms.get(key(a >> 4, b >> 4));
		if (here == null) {
			return;
		}
		for (Room room : here) {
			if (a >= room.a0 && a <= room.a1 && b >= room.b0 && b <= room.b1) {
				room.lay.at(c, a, b);
			}
		}
	}

	// small helps

	private void set(Column c, int h, BlockState state) {
		c.set(base + h, state);
	}

	private void fill(Column c, int h0, int h1, BlockState state) {
		c.fill(base + h0, base + h1, state);
	}

	private double roll(long a, long b, int salt) {
		return pyramid.roll(a, b, salt);
	}

	/** Stone that was dressed on the sides people see: the casing's white, now and then a bare one. */
	private BlockState dressed(int a, int h, int b) {
		return roll(Math.floorDiv(a + b, 5) * 31L + Math.floorDiv(h, 3), h * 7L + a, 61) < 0.07 ? p.core() : p.casing();
	}

	/** Paving with sand trodden into it. */
	private BlockState paving(int a, int b, BlockState clean) {
		return Noise.at(pyramid.seed + 62, a, b, 13) + roll(a, b, 63) * 0.35 > 0.5 ? sand : clean;
	}

	/** A lamp in a wall: three candles on a ledge, and light enough to walk by. */
	private void lamp(Column c, int h) {
		set(c, h, candle);
		set(c, h + 1, glow);
	}

	// the street

	/** How far a corbelled ceiling stands in at a height over the floor: nothing up to its shoulders and then a block to a course. */
	private static int corbel(int up, int shoulder, int each) {
		return up <= shoulder ? 0 : (up - shoulder - 1) / each + 1;
	}

	private void street() {
		room(-STREET - 2, STREET_END, STREET + 2, DOOR, (c, a, b) -> {
			int off = Math.abs(a);
			boolean rib = Math.floorMod(b, 14) < 2;
			if (off > STREET) {
				// The walls: a skin of dressed stone, with a lamp in a niche between every two stores.
				fill(c, 0, 9, off == STREET + 1 ? dressed(a, 0, b) : p.core());
				if (off == STREET + 1) {
					for (int h = 1; h <= 8; h++) {
						set(c, h, rib ? p.casing() : h == 1 ? p.core() : dressed(a, h, b));
					}
					int apart = Math.floorMod(b - FIRST_STORE, STORE_STEP);
					if ((apart == STORE_STEP / 2 || apart == 5 || apart == STORE_STEP - 5) && Math.abs(b - WELL) > 6 && b < DOOR - 9) {
						lamp(c, 3);
					}
				}
				return;
			}
			int high = 9;
			while (corbel(high, 5, 1) > 0 && off > STREET - corbel(high, 5, 1)) {
				high--;
			}
			fill(c, 1, high - 1, air);
			set(c, high, rib && off < 3 ? p.casing() : p.core());
			boolean track = off == 2;
			set(c, 0, track ? beamZ : off == STREET ? p.casing() : Math.floorMod(b, 6) == 0 && off < 2 ? beamX : paving(a, b, p.core()));
			if (off == 0 && Math.floorMod(b - FIRST_STORE, STORE_STEP / 2) == 0) {
				set(c, high - 1, hanging);
			}
			if (b > DOOR - 26) {
				door(c, a, b, off);
			}
		});
		// Before the casing there is a gate of timber, since the hole in it was never meant to stay.
		room(-9, DOOR - 9, 9, DOOR + 1, (c, a, b) -> {
			int off = Math.abs(a), out = b - (DOOR - 9), high = 12 - Math.max(0, 6 - out) / 2;
			if (b > DOOR) {
				return;
			}
			if (off <= 6) {
				int shoulder = off < 5 ? high : high - 1 - (off - 5) * 2;
				fill(c, 1, shoulder, air);
				set(c, 0, off == 2 ? beamZ : paving(a, b, p.core()));
				for (int h = shoulder + 1; h <= high + 1; h++) {
					if (c.solid(base + h)) {
						set(c, h, out % 4 == 1 ? beamX : p.core());
					}
				}
			} else if (off == 7 && out % 4 == 1 && c.solid(base + 1)) {
				fill(c, 1, Math.min(9, pyramid.casingTop(b)), post);
			}
		});
	}

	private void door(Column c, int a, int b, int off) {
		if (Math.floorMod(b, 8) == 3) {
			// Timbers hold the first stretch up, where the stones over it were not laid for a door.
			if (off == STREET) {
				fill(c, 1, 5, post);
			}
			set(c, off == STREET ? 6 : 7 + (off < 3 ? 1 : 0), beamX);
		}
	}

	// the stores

	/** Where the door of a store is: the middle of its sill, on the street's wall. Even stores are on the west side. */
	public BlockPos storeDoor(int store) {
		int side = store % 2 == 0 ? -1 : 1;
		return pyramid.at(side * (STREET + 2), 1, storeB(store));
	}

	/** Which way out of a store is east or west: 1 when the store is on the east side of the street. */
	public static int storeSide(int store) {
		return store % 2 == 0 ? -1 : 1;
	}

	static int storeB(int store) {
		return FIRST_STORE - store / 2 * STORE_STEP;
	}

	/** The low and the high corner of what is inside a store, and of its door. */
	public BlockPos[] storeBox(int store) {
		int side = storeSide(store), b = storeB(store), near = side * STORE_FROM, far = side * (STORE_FROM + STORE_DEEP - 1);
		return new BlockPos[] {pyramid.at(Math.min(near, far), 0, b - STORE_HALF), pyramid.at(Math.max(near, far), STORE_HIGH + 1, b + STORE_HALF)};
	}

	/** The low and the high corner of the stones that shut a store. */
	public BlockPos[] storePlug(int store) {
		int side = storeSide(store), b = storeB(store), near = side * (STREET + 1), far = side * (STORE_FROM - 1);
		return new BlockPos[] {pyramid.at(Math.min(near, far), 1, b - 1), pyramid.at(Math.max(near, far), 4, b + 1)};
	}

	/** Says who knows what is painted over the door of a store. */
	public static void paint(IntFunction<Component> how) {
		words = how;
	}

	/** Over the door of every store that has been opened somebody has painted for whom. */
	Mover lintels() {
		Map<BlockPos, Integer> doors = new HashMap<>();
		for (int store = 0; store < STORES; store++) {
			doors.put(pyramid.at(storeSide(store) * STREET, 6, storeB(store)), store);
		}
		return Mover.at(1, List.copyOf(doors.keySet()), (scene, spot) -> {
			int store = doors.get(spot), side = storeSide(store);
			Component[] now = {Component.empty()};
			TextDisplayElement text = scene.add(Displays.skyLit(Displays.text(Component.empty(), Xf.at(side * 0.44, 0.1, 0).rotY(-90 * side).scale(1.5f))));
			text.setBackground(0);
			Runnable write = () -> {
				Component said = words.apply(store), next = said == null ? Component.empty() : said.copy().withColor(0xB23A26);
				if (!next.equals(now[0])) {
					now[0] = next;
					text.setText(next);
				}
			};
			scene.at(1, write);
			scene.every(40, write);
		});
	}

	private void stores() {
		for (int store = 0; store < STORES; store++) {
			int side = storeSide(store), b0 = storeB(store), kind = store % 6, number = store;
			room(side * (STREET + 1), b0 - STORE_HALF - 1, side * (STORE_FROM + STORE_DEEP), b0 + STORE_HALF + 1, (c, a, b) -> {
				int in = Math.abs(a) - STORE_FROM, off = b - b0, wide = Math.abs(off);
				if (in < 0) {
					if (wide <= 1) {
						// Shut. The stone that shuts it has the masons' mark on it.
						fill(c, 0, 0, p.casing());
						fill(c, 1, 4, p.core());
						set(c, 3, in == STREET + 1 - STORE_FROM && off == 0 ? p.marked() : p.core());
						set(c, 5, granite);
						if (in == STREET + 1 - STORE_FROM) {
							set(c, 1, off == 0 ? p.core() : p.painted());
						}
					} else if (wide == 2 && in == STREET + 1 - STORE_FROM) {
						fill(c, 1, 5, granite);
					}
					return;
				}
				if (in == STORE_DEEP || wide > STORE_HALF) {
					for (int h = 0; h <= STORE_HIGH + 1; h++) {
						set(c, h, dressed(a, h, b));
					}
					return;
				}
				set(c, 0, p.casing());
				fill(c, 1, STORE_HIGH, air);
				set(c, STORE_HIGH + 1, Math.floorMod(in, 3) == 1 ? beamZ : p.core());
				stock(c, kind, number, in, off, side);
			});
		}
	}

	/** What is in a store. There is a clear way down the middle of each, two boxes at the back and something else in every one of them. */
	private void stock(Column c, int kind, int store, int in, int off, int side) {
		int wide = Math.abs(off);
		if (in == STORE_DEEP - 1 && wide == 1) {
			set(c, 1, barrel);
			return;
		}
		if (wide < 3) {
			if (in == STORE_DEEP - 1 && off == 0) {
				set(c, 1, p.casing());
				lamp(c, 2);
			} else if (in == 5 && off == 0) {
				set(c, STORE_HIGH, hanging);
			}
			return;
		}
		double r = roll(store * 100L + in, off, 65);
		switch (kind) {
			case 0 -> {
				// Grain, in jars as high as a person.
				if (in % 3 != 2) {
					set(c, 1, wide == 4 ? Blk.of("hay_block") : pot);
					if (wide == 4) {
						set(c, 2, r < 0.6 ? pot : Blk.of("hay_block"));
						set(c, 3, r < 0.3 ? pot : air);
					}
				}
			}
			case 1 -> {
				// Linen, folded and stacked by colour, of which there is one.
				if (wide == 4) {
					fill(c, 1, 3, in % 4 == 0 ? post : Blk.of(r < 0.4 ? "white_wool" : r < 0.75 ? "bone_block[axis=z]" : "light_gray_wool"));
					set(c, 4, in % 4 == 0 ? post : plank);
				} else if (in % 5 == 2) {
					set(c, 1, basket);
				}
			}
			case 2 -> {
				// Copper: chisels, saws and what they are cast from.
				if (wide == 4) {
					set(c, 1, plank);
					set(c, 2, in % 3 == 0 ? Blk.of("cut_copper_slab") : in % 3 == 1 ? Blk.of("lightning_rod[facing=" + (side > 0 ? "east" : "west") + "]") : air);
					set(c, 4, plank);
					set(c, 5, r < 0.5 ? Blk.of("copper_block") : air);
				} else if (in % 6 == 3) {
					set(c, 1, Blk.of("copper_block"));
				}
			}
			case 3 -> {
				// Beams and rope for a boat that was going to come and fetch somebody.
				if (wide == 4) {
					fill(c, 1, 2 + (int) (r * 2), Blk.of("stripped_spruce_log[axis=x]"));
				} else if (in % 4 == 1) {
					set(c, 1, Blk.of("brown_wool"));
					set(c, 2, r < 0.5 ? Blk.of("brown_carpet") : air);
				}
			}
			case 4 -> {
				// Red paint, a year of it.
				if (wide == 4) {
					set(c, 1, r < 0.7 ? Blk.of("red_sand") : p.painted());
					set(c, 2, r < 0.3 ? Blk.of("red_sand") : air);
				} else if (in % 3 == 1) {
					set(c, 1, pot);
				}
			}
			default -> {
				// The other half of the pyramid, as high as a table, with the tip on it.
				int far = Math.max(Math.abs(in - 6), 0);
				if (wide == 4 || far > 4) {
					set(c, 1, wide == 4 && in % 4 == 0 ? candle : wide == 4 ? p.casing() : air);
				}
			}
		}
		if (kind == 5 && wide == 3 && in % 4 == 2) {
			set(c, 1, Blk.of("gold_block"));
		}
	}

	// the two shafts

	private void shafts() {
		for (int side = -1; side <= 1; side += 2) {
			boolean up = side < 0;
			room(side * (STREET + 1), WELL - 5, side * (WELL_A + 5), WELL + 5, (c, a, b) -> {
				int in = Math.abs(a) - WELL_A, off = Math.abs(b - WELL);
				if (in < -4) {
					// The way in from the street.
					if (off <= 2) {
						set(c, 0, p.casing());
						fill(c, 1, 5, air);
						set(c, 6, granite);
					} else if (off == 3) {
						fill(c, 0, 6, granite);
					}
					return;
				}
				if (in == -4 && off <= 2) {
					set(c, 0, p.casing());
					fill(c, 1, 5, air);
					set(c, 6, p.casing());
					if (off == 2) {
						lamp(c, 1);
					}
					return;
				}
				int r = Math.max(Math.abs(in), off);
				if (in == -3 && off < 2) {
					set(c, 0, p.casing());
					fill(c, 1, 3, off == 0 ? air : p.casing());
					fill(c, 4, 6, p.casing());
				}
				if (r > 2) {
					return;
				}
				if (r == 2) {
					// A ring of white stone with a lamp in it every eighth course.
					fill(c, 0, Pyramid.TOP, p.casing());
					for (int h = 12; h < Pyramid.TOP - 4; h += 12) {
						if (off == 0 || in == 0) {
							set(c, h, Blk.of("sea_lantern"));
						}
					}
					if (in == -2 && off == 0) {
						fill(c, 1, 2, up ? gate : air);
					}
					return;
				}
				if (up) {
					set(c, 0, soul);
					fill(c, 1, Pyramid.TOP, bubbles);
				} else {
					fill(c, -8, -1, water);
					set(c, -9, p.casing());
					fill(c, 0, Pyramid.TOP, air);
					fill(c, 0, 0, water);
				}
			});
		}
		// The pool under the dry shaft is wider than the shaft, and its edge can be climbed.
		room(WELL_A - 3, WELL - 1, WELL_A - 1, WELL + 1, (c, a, b) -> {
			if (a == WELL_A - 3 && b == WELL) {
				set(c, 0, step);
			}
		});
	}

	// the hall

	private void hall() {
		room(-HALL_WIDE - 1, HALL_FROM - 1, HALL_WIDE + 1, STREET_END, (c, a, b) -> {
			int off = Math.abs(a), edge = Math.min(HALL_WIDE - off, Math.min(b - HALL_FROM, STREET_END - 1 - b));
			if (edge < 0) {
				if (off <= STREET && b == STREET_END) {
					return;
				}
				for (int h = 0; h <= HALL_HIGH + 2; h++) {
					set(c, h, Math.floorMod(h, 5) == 0 ? p.casing() : dressed(a, h, b));
				}
				return;
			}
			int up = HALL_HIGH - Math.max(0, 4 - edge);
			fill(c, 1, up, air);
			set(c, up + 1, p.casing());
			boolean border = edge == 1 || edge == 6;
			set(c, 0, border ? granite : paving(a, b, (Math.floorDiv(a, 3) + Math.floorDiv(b, 3) & 1) == 0 ? p.casing() : p.core()));
			// Six piers, each one block of granite, carry beams of the same.
			boolean pier = Math.abs(off - 9) <= 1 && Math.floorMod(b - HALL_FROM - 5, 12) < 3 && b < STREET_END - 4;
			boolean line = Math.abs(off - 9) <= 1 || Math.floorMod(b - HALL_FROM - 5, 12) == 1;
			if (line && edge >= 2) {
				fill(c, HALL_HIGH - 2, up, granite);
			}
			if (pier) {
				fill(c, 1, HALL_HIGH - 3, granite);
				boolean middle = Math.floorMod(b - HALL_FROM - 5, 12) == 1;
				if (middle && off != 9 || !middle && off == 9) {
					lamp(c, 4);
				}
			} else if (edge == 1 && Math.floorMod(a * 3 + b, 8) == 2 && b < STREET_END - 2 && b > HALL_FROM + 2 && off > 6) {
				set(c, HALL_HIGH - 5, glow);
			}
			if (off == 0 && Math.floorMod(b - HALL_FROM - 5, 12) == 7) {
				set(c, HALL_HIGH, Blk.of("iron_chain"));
				set(c, HALL_HIGH - 1, Blk.of("iron_chain"));
				set(c, HALL_HIGH - 2, hanging);
			}
			if (off == 0 && Math.floorMod(b - HALL_FROM - 5, 6) == 4) {
				set(c, HALL_HIGH - 4, bright);
			}
		});
		// The ladder down to the chamber nobody finished.
		room(HALL_WIDE - 4, HALL_FROM + 1, HALL_WIDE, HALL_FROM + 5, (c, a, b) -> {
			int da = Math.abs(a - LADDER_A), db = Math.abs(b - LADDER_B);
			if (Math.max(da, db) == 2) {
				if (a != LADDER_A - 2 || db > 1) {
					set(c, 1, p.casing());
				}
				fill(c, LOWER + 9, -1, p.core());
				return;
			}
			fill(c, LOWER + 1, 0, air);
			if (a == LADDER_A - 1 && db == 0) {
				fill(c, LOWER + 1, 0, ladder);
			} else if (a == LADDER_A + 1 && db == 1) {
				for (int h = LOWER + 12; h < -3; h += 10) {
					set(c, h, dim);
				}
			}
		});
	}

	// up

	/** The low passage: five wide, seven high and one up for every two along. */
	private void climb() {
		room(UP_A - 3, LANDING_B, UP_A + 3, HALL_FROM, (c, a, b) -> {
			int along = HALL_FROM - b, half = along, h = half / 2, off = Math.abs(a - UP_A);
			if (off == 3) {
				fill(c, h - 1, h + 8, along % 9 == 4 ? granite : p.core());
				if (along % 9 == 0) {
					lamp(c, h + 3);
				}
				return;
			}
			fill(c, h + 1, h + 7 - (off == 2 ? 1 : 0), air);
			fill(c, h - 1, h, p.core());
			set(c, h + 8 - (off == 2 ? 1 : 0), p.core());
			if (half % 2 == 1) {
				set(c, h + 1, off == 2 ? roughStep : step);
			} else {
				set(c, h, off == 2 ? p.core() : full);
			}
			if (off == 2 && along % 6 == 3) {
				set(c, h + (half % 2 == 1 ? 1 : 0), beamZ);
			}
		});
		// The landing, where the way turns round.
		room(UP_A - 5, LANDING_B - 20, 13, LANDING_B, (c, a, b) -> {
			int edge = Math.min(Math.min(a - UP_A + 4, 12 - a), b - LANDING_B + 19);
			if (edge < 0) {
				fill(c, LANDING, LANDING + 13, dressed(a, 0, b));
				return;
			}
			int up = LANDING + 12 - Math.max(0, 3 - edge);
			set(c, LANDING, edge == 1 ? granite : paving(a, b, p.casing()));
			fill(c, LANDING + 1, up, air);
			set(c, up + 1, p.casing());
			if (edge == 0 && Math.floorMod(a + b, 9) == 0 && b < LANDING_B - 3) {
				set(c, LANDING + 1, p.casing());
				lamp(c, LANDING + 2);
			}
		});
	}

	/** How far to each side of the middle the gallery is open at a height over its floor. */
	static int galleryWide(int up) {
		return up <= 12 ? 5 : Math.max(0, 5 - (up - 13) / 4 - 1);
	}

	/** The great gallery: thirty four high, its walls closing in by a block with every course, a stair in the middle and a bench on each side. */
	private void gallery() {
		room(-7, GALLERY, 7, GALLERY + GALLERY_LONG + 7, (c, a, b) -> {
			int along = Math.min(GALLERY_LONG, b - GALLERY), h = LANDING + along / 2, off = Math.abs(a);
			boolean level = b - GALLERY >= GALLERY_LONG, odd = along % 2 == 1;
			if (off > 5) {
				for (int up = -1; up <= 14; up++) {
					set(c, h + up, (h + up) % 4 == 0 ? p.casing() : dressed(a, h + up, b));
				}
				return;
			}
			int top = 34;
			while (top > 12 && off > galleryWide(top)) {
				top--;
			}
			fill(c, h - 1, h, p.casing());
			fill(c, h + 1, h + top, air);
			for (int up = top + 1; up <= Math.min(35, top + 4); up++) {
				set(c, h + up, p.casing());
			}
			if (off == 0 && along % 10 == 5) {
				// Light with nothing that gives it, so that the ceiling can be seen from the stair.
				set(c, h + 9, bright);
				set(c, h + 20, bright);
				set(c, h + 29, bright);
			}
			if (off <= 2 || level) {
				if (odd) {
					set(c, h + 1, step);
				} else {
					set(c, h, off == 2 ? granite : full);
				}
				return;
			}
			// The benches, with a socket every sixth block that held the beams which held the stones.
			fill(c, h + 1, h + 1, p.casing());
			if (odd) {
				set(c, h + 2, step);
			}
			if (off == 5 && along % 8 == 6) {
				set(c, h + 2, p.casing());
				lamp(c, h + 3);
			} else if (off == 4 && along % 6 == 0) {
				set(c, h + 1, dark);
			}
		});
		room(-7, GALLERY + GALLERY_LONG + 8, 7, GALLERY + GALLERY_LONG + 9, (c, a, b) -> {
			for (int h = STEP; h < STEP + 36; h++) {
				set(c, h, Math.floorMod(h, 5) == 0 ? granite : dressed(a, h, b));
			}
		});
		// Three slabs of granite in their slots, raised. Under each is just room enough.
		room(-3, GALLERY + GALLERY_LONG + 8, 3, LEVEL_FROM - 1, (c, a, b) -> {
			int off = Math.abs(a), slot = Math.floorMod(b - GALLERY - GALLERY_LONG - 8, 3);
			if (off == 3) {
				fill(c, STEP, STEP + 9, granite);
				return;
			}
			set(c, STEP, granite);
			fill(c, STEP + 1, STEP + 8, air);
			if (slot == 1) {
				fill(c, STEP + 4, STEP + 8, raw);
			}
			set(c, STEP + 9, granite);
			if (slot == 2 && off == 2) {
				set(c, STEP + 4, Blk.of("polished_granite_slab[type=top]"));
				lamp(c, STEP + 5);
			}
		});
	}

	// the chamber of the level

	private void levelChamber() {
		room(-LEVEL_WIDE - 1, LEVEL_FROM - 1, LEVEL_WIDE + 1, LEVEL_TO + 1, (c, a, b) -> {
			int off = Math.abs(a), edge = Math.min(LEVEL_WIDE - off, Math.min(b - LEVEL_FROM, LEVEL_TO - b));
			if (edge < 0) {
				if (off <= 2 && b < LEVEL_FROM) {
					fill(c, LEVEL_H + 4, LEVEL_H + LEVEL_HIGH + 1, granite);
					return;
				}
				for (int h = LEVEL_H; h <= LEVEL_H + LEVEL_HIGH + 1; h++) {
					// Five courses of granite, polished, with a joint nobody can get a knife in.
					set(c, h, Math.floorMod(h - LEVEL_H, 5) == 0 || Math.floorMod(a * 3 + b + (h - LEVEL_H) / 5 * 4, 9) == 0 ? raw : granite);
				}
				return;
			}
			set(c, LEVEL_H, edge == 2 ? dark : granite);
			fill(c, LEVEL_H + 1, LEVEL_H + LEVEL_HIGH, air);
			// Nine beams lie across it, each as long as the room is wide.
			set(c, LEVEL_H + LEVEL_HIGH + 1, Math.floorMod(a + 22, 5) == 0 ? raw : granite);
			if (edge == 0 && (Math.floorMod(a, 11) == 0 && off > 2 || off == LEVEL_WIDE && Math.floorMod(b - LEVEL_FROM, 11) == 0)) {
				set(c, LEVEL_H + 1, granite);
				lamp(c, LEVEL_H + 2);
			}
			if (Math.floorMod(a, 8) == 4 && Math.floorMod(b - LEVEL_FROM, 8) == 3) {
				set(c, LEVEL_H + 7, bright);
				set(c, LEVEL_H + 14, bright);
				set(c, LEVEL_H + 21, bright);
			}
			plinth(c, a, b - LEVEL_B);
			box(c, a, b - LEVEL_B);
			if (a == 7 && b == LEVEL_B - 3) {
				set(c, LEVEL_H + 1, Blk.of("lectern[facing=north]"));
			}
		});
	}

	/** Two steps of white stone under the level. */
	private void plinth(Column c, int a, int b) {
		int r = Math.max(Math.abs(a), Math.abs(b));
		if (r > 5) {
			return;
		}
		if (r == 5) {
			set(c, LEVEL_H + 1, step);
		} else if (r >= 3) {
			set(c, LEVEL_H + 1, full);
			if (Math.abs(a) == 4 && Math.abs(b) == 4) {
				set(c, LEVEL_H + 2, candle);
				set(c, LEVEL_H + 3, glow);
			}
		} else {
			set(c, LEVEL_H + 1, full);
			set(c, LEVEL_H + 2, r == 2 ? step : p.casing());
			if (r == 0) {
				set(c, LEVEL_H + 3, p.level());
			}
		}
	}

	/** A box of granite at the west end, with its lid beside it. It was cut for this room and is too wide for the door. */
	private void box(Column c, int a, int b) {
		int da = a + 15, w = Math.abs(da), d = Math.abs(b);
		if (w <= 2 && d <= 4) {
			set(c, LEVEL_H + 1, raw);
			if (w == 2 || d == 4) {
				fill(c, LEVEL_H + 2, LEVEL_H + 3, raw);
			} else if (w == 0 && d == 0) {
				set(c, LEVEL_H + 2, Blk.of("chest[facing=east]"));
			} else {
				set(c, LEVEL_H + 2, sand);
			}
		} else if (da == 4 && d <= 4) {
			set(c, LEVEL_H + 1, raw);
			set(c, LEVEL_H + 2, raw);
		}
	}

	// up to the field

	/** Which step of the stair a place is: once round is sixteen, four to a side, and the way in is at the first four. */
	private static int tread(int da, int db) {
		// da and db run from -2 to 2, and the steps go round the rim of that.
		if (db == -2 && da < 2) {
			return da + 2;
		}
		if (da == 2 && db < 2) {
			return 4 + db + 2;
		}
		if (db == 2 && da > -2) {
			return 8 + 2 - da;
		}
		return 12 + 2 - db;
	}

	private void masonsStair() {
		// A passage from the top of the gallery, cut by whoever could not wait for the next course.
		room(5, GALLERY + GALLERY_LONG + 1, STAIR_A + 1, GALLERY + GALLERY_LONG + 5, (c, a, b) -> {
			int off = Math.abs(b - GALLERY - GALLERY_LONG - 3);
			tunnel(c, STEP, off, a, a == 6);
		});
		room(STAIR_A - 2, GALLERY + GALLERY_LONG + 1, STAIR_A + 2, STAIR_B - 3, (c, a, b) -> tunnel(c, STEP, Math.abs(a - STAIR_A), b, false));
		room(STAIR_A - 3, STAIR_B - 3, STAIR_A + 3, STAIR_B + 3, (c, a, b) -> {
			int da = a - STAIR_A, db = b - STAIR_B, r = Math.max(Math.abs(da), Math.abs(db));
			if (r == 3) {
				fill(c, STEP - 1, Pyramid.TOP, p.core());
				if (db == -3 && Math.abs(da) <= 1) {
					fill(c, STEP + 1, STEP + 4, air);
				}
				return;
			}
			if (r < 2) {
				fill(c, STEP - 1, Pyramid.TOP, p.casing());
				return;
			}
			fill(c, STEP + 1, Pyramid.TOP + 3, air);
			set(c, STEP, p.core());
			int at = tread(-da, db);
			for (int n = at; ; n += 16) {
				// Half a block to a step, so a turn is eight blocks up.
				int h = STEP + n / 2;
				if (h > Pyramid.TOP || h == Pyramid.TOP && n % 2 == 1) {
					break;
				}
				if (n % 2 == 1) {
					set(c, h + 1, step);
					set(c, h, p.core());
				} else {
					set(c, h, p.core());
				}
			}
			if (at % 8 == 3) {
				for (int h = STEP + 6 + at / 2; h < Pyramid.TOP - 3; h += 8) {
					set(c, h, glow);
				}
			}
		});
		for (int up = 0; up < 2; up++) {
			// The low rooms over the chamber, that keep the weight of the rest off it. Friends of somebody signed them.
			int floor = LEVEL_H + LEVEL_HIGH + 3 + up * 8, room = up;
			room(-LEVEL_WIDE - 1, LEVEL_FROM - 1, LEVEL_WIDE + 1, LEVEL_TO + 1, (c, a, b) -> {
				int edge = Math.min(LEVEL_WIDE - Math.abs(a), Math.min(b - LEVEL_FROM, LEVEL_TO - b));
				if (edge < 0) {
					for (int h = floor; h <= floor + 5; h++) {
						boolean sign = b < LEVEL_FROM && Math.floorMod(a, 9) == 0 && h == floor + 3 || a < -LEVEL_WIDE && Math.floorMod(b, 6) == 0 && h == floor + 3;
						set(c, h, sign ? p.marked() : p.core());
					}
					return;
				}
				int beam = Math.floorMod(a + 22, 5);
				set(c, floor, beam == 0 ? raw : granite);
				if (beam > 0 && beam < 4 && edge > 0 && roll(Math.floorDiv(a + 22, 5), room, 66) < 0.4) {
					set(c, floor + 1, step);
				}
				fill(c, floor + (c.solid(base + floor + 1) && c.get(base + floor + 1) == step ? 2 : 1), floor + 4, air);
				set(c, floor + 5, beam == 0 ? raw : granite);
				if (edge == 1 && Math.floorMod(a, 12) == 3) {
					set(c, floor + 1, lone);
					set(c, floor + 2, dim);
				}
			});
			room(LEVEL_WIDE + 1, STAIR_B - 1, STAIR_A - 3, STAIR_B + 1, (c, a, b) -> {
				int off = Math.abs(b - STAIR_B);
				fill(c, floor + 1, floor + 3, air);
				set(c, floor, p.core());
				if (off == 1 && a == LEVEL_WIDE + 4) {
					set(c, floor + 2, dim);
				}
			});
		}
	}

	/** A passage cut in a hurry: tool marks, props and no two blocks of the wall quite in line. */
	private void tunnel(Column c, int floor, int off, int along, boolean mouth) {
		if (off > 2) {
			return;
		}
		boolean wall = off == 2 && (roll(along, off, 67) < 0.55 || Math.floorMod(along, 7) == 0);
		set(c, floor, p.core());
		if (wall) {
			fill(c, floor + 1, floor + 5, Math.floorMod(along, 7) == 0 ? post : p.core());
			if (Math.floorMod(along, 7) == 0) {
				set(c, floor + 3, lantern);
				set(c, floor + 4, air);
			}
			return;
		}
		fill(c, floor + 1, floor + 4 + (off == 0 ? 1 : 0), air);
		set(c, floor + 5 + (off == 0 ? 1 : 0), Math.floorMod(along, 7) == 0 ? along > 100 ? beamX : beamZ : p.core());
	}

	// the second chamber

	/** Right under where the tip would be, with a roof like a tent. The people sent used it to draw in. */
	private void second() {
		room(6, LANDING_B, 12, -SECOND_DEEP - 1, (c, a, b) -> {
			int off = Math.abs(a - 9);
			if (off == 3) {
				fill(c, LANDING, LANDING + 6, Math.floorMod(b, 11) == 0 ? p.casing() : p.core());
				if (Math.floorMod(b, 11) == 5) {
					lamp(c, LANDING + 3);
				}
				return;
			}
			set(c, LANDING, off == 2 ? p.core() : p.casing());
			fill(c, LANDING + 1, LANDING + 5 - (off == 2 ? 1 : 0), air);
			set(c, LANDING + 6 - (off == 2 ? 1 : 0), p.core());
		});
		room(-SECOND_WIDE - 1, -SECOND_DEEP - 1, SECOND_WIDE + 1, SECOND_DEEP + 1, (c, a, b) -> {
			int edge = Math.min(SECOND_WIDE - Math.abs(a), SECOND_DEEP - Math.abs(b));
			int roof = LANDING + 14 + (SECOND_DEEP - Math.abs(b));
			if (edge < 0) {
				boolean way = b < 0 && Math.abs(a - 9) <= 2 && Math.abs(a) <= SECOND_WIDE;
				for (int h = LANDING; h <= Math.max(roof, LANDING + 14); h++) {
					if (way && h > LANDING && h < LANDING + 6) {
						continue;
					}
					set(c, h, Math.floorMod(h - LANDING, 5) == 0 ? p.casing() : dressed(a, h, b));
				}
				niche(c, a, b);
				return;
			}
			set(c, LANDING, plan(a, b));
			fill(c, LANDING + 1, roof, air);
			set(c, roof + 1, Math.floorMod(a, 4) == 0 ? p.core() : p.casing());
			set(c, roof + 2, p.casing());
			if (edge == 0 && Math.floorMod(a, 6) == 3 && Math.abs(b) == SECOND_DEEP) {
				lamp(c, LANDING + 5);
				set(c, LANDING + 4, p.casing());
			}
			if (Math.floorMod(a, 8) == 0 && Math.floorMod(b, 8) == 0) {
				set(c, LANDING + 9, bright);
				set(c, LANDING + 17, bright);
			}
		});
	}

	/** The whole pyramid drawn on the floor in red, a block to forty five, with the part that is there filled in. */
	private BlockState plan(int a, int b) {
		int r = Math.max(Math.abs(a), Math.abs(b));
		if (r > 10) {
			return p.casing();
		}
		if (r == 10 || Math.abs(a) == Math.abs(b) || r == 0) {
			return p.painted();
		}
		return r > 6 ? p.core() : p.casing();
	}

	/** A niche in the east wall that steps in five times. Whatever it was for was never brought. */
	private void niche(Column c, int a, int b) {
		if (a > SECOND_WIDE && a <= SECOND_WIDE + 1 && Math.abs(b) <= 3) {
			fill(c, LANDING + 1, LANDING + 11 - Math.abs(b) * 2, air);
			set(c, LANDING, granite);
			if (b == 0) {
				set(c, LANDING + 1, p.casing());
				lamp(c, LANDING + 2);
			}
		}
	}

	// the finished door and the way down

	private void north() {
		// The door: a porch cut back into the casing, with two pairs of beams leaning together over it.
		room(-17, NORTH_B - NORTH_H - 2, 17, NORTH_B + 8, (c, a, b) -> {
			int off = Math.abs(a), in = b - NORTH_B;
			int peak = NORTH_H + 22 - off;
			if (in < 0) {
				porch(c, in, off, Pyramid.smooth(Pyramid.in(a + 0.5, b + 0.5)));
				return;
			}
			if (peak < NORTH_H + 6) {
				return;
			}
			for (int h = NORTH_H; h <= peak; h++) {
				int under = peak - h;
				BlockState s = under < 3 ? p.casing() : under < 4 ? dark : under < 7 ? p.casing() : p.core();
				if (off <= 3 && h > NORTH_H && h <= NORTH_H + 8 - (off == 3 ? 1 : 0) || under >= 7 && in < 4 && off < 14 && h > NORTH_H) {
					s = air;
				}
				set(c, h, s);
			}
			set(c, NORTH_H, off <= 3 ? p.casing() : granite);
			if (off == 5 && in == 2) {
				set(c, NORTH_H + 1, granite);
				lamp(c, NORTH_H + 2);
			}
			fill(c, peak + 1, Math.max(peak + 1, Pyramid.smooth(Pyramid.in(a + 0.5, b + 0.5)) + 1), in < 6 ? air : p.casing());
		});
		int run = 2 * (NORTH_H - LOWER), end = NORTH_B + 4 + run;
		room(-4, NORTH_B + 4, 4, end, (c, a, b) -> {
			int along = b - NORTH_B - 4, half = along, off = Math.abs(a);
			int h = NORTH_H - (half + 1) / 2;
			if (off == 4) {
				fill(c, h - 1, h + 9, along % 10 == 5 ? granite : p.core());
				if (along % 10 == 0) {
					lamp(c, h + 4);
				}
				return;
			}
			fill(c, h - 1, h, p.core());
			fill(c, h + 1, h + 8 - (off == 3 ? 1 : 0), air);
			set(c, h + 9 - (off == 3 ? 1 : 0), p.core());
			if (half % 2 == 1) {
				set(c, h + 1, step);
			} else {
				set(c, h, full);
			}
		});
		// Level from there, with a side passage every forty blocks that somebody marked out and somebody else began.
		room(-4, end, 4, 8, (c, a, b) -> {
			int off = Math.abs(a);
			set(c, LOWER, off == 3 ? p.core() : paving(a, b, p.core()));
			if (off < 4) {
				fill(c, LOWER + 1, LOWER + 6 - (off == 3 ? 1 : 0), air);
				set(c, LOWER + 7 - (off == 3 ? 1 : 0), p.core());
				return;
			}
			if (Math.floorMod(b, 10) == 5) {
				lamp(c, LOWER + 3);
			}
		});
		for (int i = 0; i < 8; i++) {
			int middle = end + 24 + i * 38, side = i % 2 == 0 ? 1 : -1, deep = new int[] {17, 0, 9, 3, 24, 0, 12, 0}[i];
			if (middle > -8) {
				break;
			}
			room(side * 4, middle - 4, side * (6 + deep), middle + 4, (c, a, b) -> {
				int in = Math.abs(a) - 4, off = Math.abs(b - middle);
				if (in < deep) {
					if (off <= 2) {
						fill(c, LOWER + 1, LOWER + 5, air);
						set(c, LOWER, p.core());
						if (in > deep - 4 && off == 2 && deep > 6) {
							set(c, LOWER + 1, sand);
						}
					}
				} else if (in == deep && off <= 3) {
					// Where they stopped there is only the outline of the rest.
					boolean line = off == 3 || off == 0 && deep == 0;
					for (int h = LOWER + 1; h <= LOWER + 6; h++) {
						if (line || h == LOWER + 6) {
							set(c, h, p.painted());
						}
					}
				}
				if (in == 0 && off == 3 && deep > 0) {
					fill(c, LOWER + 1, LOWER + 5, p.painted());
				}
			});
		}
	}

	/** What is before the finished door: a flat to stand on and a stair of white stone down to the desert, cut into the casing, with a cheek on each side. */
	private void porch(Column c, int in, int off, int stone) {
		int down = Math.max(0, -3 - in), h = NORTH_H - down;
		if (off > 9 || h < 0 || off > 5 && h >= stone) {
			return;
		}
		if (off > 5) {
			// The cheeks go down in blocks of four, each with a flat top.
			int top = Math.min(stone, NORTH_H - down / 4 * 4 + 1);
			if (in >= -3 || off > 7) {
				if (off > 7 && in < -3) {
					return;
				}
				top = NORTH_H;
			}
			fill(c, top + 1, Math.max(top + 1, stone + 1), air);
			fill(c, Math.max(0, h - 1), top, granite);
			return;
		}
		fill(c, 0, h, p.casing());
		fill(c, h + 1, Math.max(h + 3, stone + 1), air);
		if (down > 0 && h > 0) {
			set(c, h, flight);
		}
	}

	/** The chamber nobody finished: cut down from the roof, so that its far half is still only a floor at the height of a table and a red line. */
	private void lower() {
		room(-26, 8, 22, 58, (c, a, b) -> {
			double rough = Noise.at(pyramid.seed + 68, a, b, 9) * 1.6;
			int edge = (int) Math.floor(Math.min(Math.min(a + 25, 21 - a), Math.min(b - 9, 57 - b)) + rough);
			if (edge < 0) {
				return;
			}
			int shaft = Math.max(Math.abs(a - LADDER_A), Math.abs(b - LADDER_B));
			if (shaft <= 1 || a == LADDER_A - 2 && b == LADDER_B) {
				// The ladder comes down here on a post of its own.
				fill(c, LOWER - 1, LOWER, p.core());
				if (shaft == 2) {
					fill(c, LOWER + 1, LOWER + 9, post);
				}
				return;
			}
			int left = b < 30 || shaft <= 4 || a > 8 ? 0 : (int) Math.round(Math.min(5, (b - 28) * 0.28 + 1.5 * roll(Math.floorDiv(a, 4), Math.floorDiv(b, 4), 69)));
			if (Math.abs(a + 4) <= 1 && b >= 30) {
				// A trench down the middle, for whoever took the rubble out.
				left = Math.min(left, Math.max(0, (b - 44) / 2));
			}
			fill(c, LOWER - 1, LOWER + left, p.core());
			fill(c, LOWER + left + 1, LOWER + 9, air);
			set(c, LOWER + 10, p.core());
			if (left > 0 && (Math.floorMod(a, 8) == 0 || Math.floorMod(b, 8) == 0) && Math.abs(a + 4) > 2) {
				set(c, LOWER + left, p.painted());
			} else if (left == 0 && edge > 2 && roll(a, b, 70) < 0.02) {
				set(c, LOWER + 1, roughStep);
			}
			if (edge == 0 && Math.floorMod(a * 3 + b, 13) == 0 || left > 1 && Math.floorMod(a, 8) == 4 && Math.floorMod(b, 8) == 4) {
				set(c, LOWER + left + 1, lantern);
			} else if (Math.floorMod(a, 9) == 4 && Math.floorMod(b, 9) == 4) {
				set(c, LOWER + 8, glow);
			}
			int pit = Math.max(Math.abs(a + 14), Math.abs(b - 20));
			if (pit < 4) {
				// Somebody began to look under it.
				fill(c, LOWER - 9 + pit, LOWER, air);
				set(c, LOWER - 10 + pit, p.core());
				if (pit == 3) {
					fill(c, LOWER - 3, LOWER, air);
					set(c, LOWER - 4 + (b - 20 + 3) / 2, p.core());
				}
			}
		});
	}
}
