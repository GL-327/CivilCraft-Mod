package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * An elephant of E12 in whole blocks: the same drawing as {@link Elephant}, a block for each step of it, three thick and five where the castle is.
 * It is for people whose game shows them no displays. A block is asked where it falls on him and not the other way round, so there is no hole in
 * him whichever way he stands.
 */
public final class ElephantBlocks {
	/** The colours of cloth they wear, in the order of the dyes the painted ones have, and each a shade darker. */
	private static final String[] CLOTH = {"red_concrete", "blue_concrete", "orange_concrete", "green_concrete", "purple_concrete", "black_concrete"}, SHADE = {"red_terracotta", "blue_terracotta", "orange_terracotta", "green_terracotta",
		"purple_terracotta", "gray_concrete"};
	private static final double THICK = 1.5, WALLS = 2.5;

	private static ElephantBlocks drawn;

	private final BlockState[][] rows;
	/** One for the cloth and two for the cloth in shade, nought for anything else. */
	private final byte[][] dyed;
	private final int left, top;
	private final BlockState wood = Blk.of("spruce_planks"), board = Blk.of("oak_planks"), hide = Blk.of("gray_concrete"), knee = Blk.of("light_gray_concrete"), shin = Blk.of("light_gray_terracotta"), nail = Blk.of("pink_concrete"), pin = Blk.of("gold_block"),
		foot = Blk.of("white_terracotta");

	private ElephantBlocks(JsonObject json) {
		left = json.get("left").getAsInt();
		top = json.get("top").getAsInt();
		Map<String, BlockState> key = new java.util.HashMap<>();
		json.getAsJsonObject("key").entrySet().forEach(each -> key.put(each.getKey(), Blk.of(each.getValue().getAsString())));
		JsonArray lines = json.getAsJsonArray("rows");
		rows = new BlockState[lines.size()][];
		dyed = new byte[lines.size()][];
		for (int y = 0; y < rows.length; y++) {
			String line = lines.get(y).getAsString();
			rows[y] = new BlockState[line.length()];
			dyed[y] = new byte[line.length()];
			for (int x = 0; x < line.length(); x++) {
				String c = line.substring(x, x + 1);
				dyed[y][x] = (byte) (c.equals("D") ? 1 : c.equals("d") ? 2 : 0);
				rows[y][x] = c.equals(".") ? null : dyed[y][x] > 0 ? wood : key.get(c);
			}
		}
	}

	public static synchronized ElephantBlocks get() {
		if (drawn == null) {
			try (InputStream in = ElephantBlocks.class.getResourceAsStream("/civilcraft/crossing_elephant.json")) {
				drawn = new ElephantBlocks(JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
			} catch (IOException error) {
				throw new UncheckedIOException(error);
			}
		}
		return drawn;
	}

	/** Every block of one who stands at {@code at}. {@code size} makes him larger and nothing of him is laid from {@code roof} up. */
	public Long2ObjectOpenHashMap<BlockState> lay(Vec3 at, double heading, double slope, double steps, int dye, double size, int roof) {
		Long2ObjectOpenHashMap<BlockState> out = new Long2ObjectOpenHashMap<>(4096);
		BlockState cloth = Blk.of(CLOTH[dye % CLOTH.length]), shade = Blk.of(SHADE[dye % SHADE.length]);
		double[][] legs = legs(steps);
		double cos = Math.cos(heading), sin = Math.sin(heading), fore = 30 * size, rear = 25 * size, wide = 2.6 * size + 1, high = 83 * size;
		double minX = Math.min(-rear * cos, fore * cos) - wide * Math.abs(sin) - 7 * size, maxX = Math.max(-rear * cos, fore * cos) + wide * Math.abs(sin) + 7 * size;
		double minZ = Math.min(-rear * sin, fore * sin) - wide * Math.abs(cos) - 7 * size, maxZ = Math.max(-rear * sin, fore * sin) + wide * Math.abs(cos) + 7 * size;
		for (int x = (int) Math.floor(at.x + minX); x <= at.x + maxX; x++) {
			for (int z = (int) Math.floor(at.z + minZ); z <= at.z + maxZ; z++) {
				double dx = x + 0.5 - at.x, dz = z + 0.5 - at.z, b = (dz * cos - dx * sin) / size;
				if (Math.abs(b) > WALLS + 0.3) {
					continue;
				}
				double along = dx * cos + dz * sin;
				for (int y = (int) Math.floor(at.y - 4 * size); y < Math.min(roof, at.y + high); y++) {
					double up = y + 0.5 - at.y, a = (along * Math.cos(slope) + up * Math.sin(slope)) / size, h = (up * Math.cos(slope) - along * Math.sin(slope)) / size;
					if (h < 0 || a < -rear || a > fore) {
						continue;
					}
					BlockState block = at(a, h, b, legs, cloth, shade);
					if (block != null) {
						out.put(BlockPos.asLong(x, y, z), block);
					}
				}
			}
		}
		return out;
	}

	private BlockState at(double a, double h, double b, double[][] legs, BlockState cloth, BlockState shade) {
		double thick = Math.abs(b);
		if (h < 22 && thick > 0.5 && thick <= 2.0) {
			BlockState leg = leg(a, h, legs[b > 0 ? 0 : 2], legs[b > 0 ? 1 : 3]);
			if (leg != null) {
				return leg;
			}
		}
		int x = (int) Math.floor(a) - left, y = top - (int) Math.floor(h);
		if (y < 0 || y >= rows.length || x < 0 || x >= rows[y].length || rows[y][x] == null) {
			return null;
		}
		if (h >= 41) {
			if (thick > WALLS) {
				return null;
			}
			// The castle is two painted walls with floors between them.
			boolean floor = near(h, ElephantCastle.DECK) || near(h, ElephantCastle.WALK) || near(h, ElephantCastle.REAR) && a < -3.9 || near(h, ElephantCastle.FRONT) && a > 1.5;
			return thick > WALLS - 1 ? rows[y][x] : floor ? board : null;
		}
		if (thick > THICK) {
			return null;
		}
		// Between the two faces he is a board, and that is what is seen of him from in front.
		return thick < 0.5 ? wood : dyed[y][x] == 1 ? cloth : dyed[y][x] == 2 ? shade : rows[y][x];
	}

	private static boolean near(double h, double floor) {
		return h < floor && h >= floor - 1;
	}

	/** Where hip, knee, ankle and foot of each leg are, forward and up. */
	private static double[][] legs(double steps) {
		Elephant.Pin[] pins = Elephant.pose(steps, 0);
		double[][] all = new double[4][];
		for (int leg = 0; leg < 4; leg++) {
			Elephant.Pin thigh = pins[9 + leg * 3], shin = pins[10 + leg * 3], foot = pins[11 + leg * 3];
			all[leg] = new double[] {thigh.a(), thigh.h(), shin.a(), shin.h(), foot.a(), foot.h()};
		}
		return all;
	}

	private BlockState leg(double a, double h, double[] hind, double[] fore) {
		for (double[] leg : new double[][] {hind, fore}) {
			double low = leg[5] - 2.8;
			if (h >= low && h < leg[5] + 0.4 && a > leg[4] - 4.6 && a < leg[4] + 5.4) {
				return h < low + 1.2 && Math.floorMod((int) Math.floor(a - leg[4]), 2) == 0 ? nail : foot;
			}
			if (Math.hypot(a - leg[2], h - leg[3]) < 0.8 || Math.hypot(a - leg[0], h - leg[1]) < 0.9) {
				return pin;
			}
			if (off(a, h, leg[2], leg[3], leg[4], leg[5]) < 3.2) {
				return h > leg[3] - 2 ? knee : shin;
			}
			if (off(a, h, leg[0], leg[1], leg[2], leg[3]) < 4.0) {
				return hide;
			}
		}
		return null;
	}

	/** How far a place is from the line between two others. */
	private static double off(double a, double h, double a0, double h0, double a1, double h1) {
		double da = a1 - a0, dh = h1 - h0, t = Math.clamp(((a - a0) * da + (h - h0) * dh) / (da * da + dh * dh), 0, 1);
		return Math.hypot(a - a0 - da * t, h - h0 - dh * t);
	}
}
