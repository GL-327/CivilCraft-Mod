package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.gather.Gathering;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.mobs.Loot;
import com.civilcraft.mobs.MobTiers;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.Mobs;
import com.civilcraft.mobs.boss.Move;
import com.civilcraft.mobs.look.Look;
import com.civilcraft.slayer.Body;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Beam;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Telegraph;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import com.civilcraft.world.copies.Kit;
import com.civilcraft.world.copies.Notice;
import com.civilcraft.world.copies.Letter;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

/**
 * Copy E9, Final Order. Subject: the order on the desk at the post in D9, unread. It was carried out everywhere to the letter, so
 * everything in it is sealed: trees wrapped and taped, rivers boarded over, hills sandbagged, every door shut with tape and a stamp.
 * The one thing only this copy does is to cut seals. Each seal is cut open for what the order left behind it (stores, kit and rooms
 * nobody opened), costs the copy's patience and comes back by itself. The copy keeps mending itself shut.
 */
public final class FinalOrder extends Copy {
	private static final String[] PARTS = {"wrapped_wood", "boarded_river", "sandbag_hills", "crease_fields"};
	private static final String SEAL = "finalorder_stamped_seal";
	private static final double FOR_SEAL = 2;
	private static final int TAPE = 0xF0C020;
	private static final int WAX = 0xC83828;
	private static final int INK = 0x2A2A44;
	/** The tags the copy's own creatures carry, as Packs gives them. */
	private static final String LOCAL_TAG = "cc_copy_local";
	private static final String HUNTER_TAG = "cc_copy_hunter";
	/** Seconds in a window of the paper turning over. */
	private static final int TURN_EVERY = 540;
	private static final Map<UUID, long[]> TALLY = new HashMap<>();
	private static final Map<UUID, double[]> STILL = new HashMap<>();
	private static final Map<UUID, Integer> CUTS = new HashMap<>();
	private static final List<Mend> MENDS = new ArrayList<>();
	private static Tasks.Handle ticker;
	private static boolean listening;
	private static Acts acts;
	private static MobType wrapped;
	private static MobType clerk;
	private static MobType sealer;
	private static MobType body;

	/** A cut seal that is waiting to come back. */
	private static final class Mend {
		final ServerLevel level;
		final BlockPos pos;
		final UUID who;
		final String name;
		final long cutAt;
		long due;
		boolean away;
		int tries;

		Mend(ServerLevel level, BlockPos pos, UUID who, String name, long cutAt, long due) {
			this.level = level;
			this.pos = pos;
			this.who = who;
			this.name = name;
			this.cutAt = cutAt;
			this.due = due;
		}
	}

	public FinalOrder() {
		super(Letter.E, 9, "Final Order", 0xC8A030);
	}

	@Override
	public String subject() {
		return "the order on the desk at the post in D-9, unread";
	}

	@Override
	public String subjectPlace() {
		return "finalorder_the_order";
	}

	@Override
	public String thinPointPlace() {
		return "finalorder_signature_hole";
	}

	@Override
	public String postPlace() {
		return "finalorder_post";
	}

	@Override
	public String arrival() {
		return "Reading: sealed. Somebody has checked every door here and checked it again.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:finalorder_sandbag", "cc:finalorder_order_paper", "cc:finalorder_taped_board");
	}

	@Override
	public String bossPlace() {
		return "finalorder_signing_room";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Sealed(seed);
	}

	/**
	 * Once a second for each person. Every nine minutes all the loose paper in sight turns over together, face down and then face
	 * up again the next time. Now and then something small goes wrong and nobody says what: tape coming off a roll with nobody near,
	 * a door shut a long way off, a stamp coming down in the next room.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		long second = level.getGameTime() / 20;
		if (second % TURN_EVERY == 301) {
			turnOver(player, level, (second / TURN_EVERY) % 2 == 0);
		}
		int roll = level.getRandom().nextInt(500);
		Vec3 here = player.position();
		if (roll < 2) {
			Acts.sound(level, here.add(-5, 1, 3), "entity.sheep.shear", 1.0, 1.7);
		} else if (roll < 3) {
			Acts.sound(level, here.add(9, 1, -4), "block.wooden_door.close", 1.0, 0.7);
		} else if (roll < 4) {
			Acts.sound(level, here.add(0, 1, -10), "block.anvil.land", 0.8, 0.5);
		}
	}

	/** Every loose sheet near somebody is turned face down (white to grey) or face up again, on the same second for everyone. */
	private static void turnOver(ServerPlayer player, ServerLevel level, boolean down) {
		net.minecraft.world.level.block.Block from = Blk.of(down ? "white_carpet" : "light_gray_carpet").getBlock();
		BlockState to = Blk.of(down ? "light_gray_carpet" : "white_carpet");
		BlockPos mid = player.blockPosition();
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		for (int x = mid.getX() - 28; x <= mid.getX() + 28; x++) {
			for (int z = mid.getZ() - 28; z <= mid.getZ() + 28; z++) {
				if (!level.hasChunk(x >> 4, z >> 4)) {
					continue;
				}
				int top = level.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
				at.set(x, top - 1, z);
				if (level.getBlockState(at).is(from)) {
					level.setBlock(at, to, 2);
				}
			}
		}
		Acts.sound(player, "item.book.page_turn", 2.0, 0.5);
		Tasks.later(6, () -> Acts.sound(player, "item.book.page_turn", 1.6, 0.7));
		Tasks.later(14, () -> Acts.sound(player, "item.book.page_turn", 1.2, 0.6));
	}

	/**
	 * Four kinds of ground in cells about 230 blocks across. Wrapped wood is rolling hills of shrinkwrap under trees sealed in plastic.
	 * Boarded river is flat mud with rivers that have been decked over, hatched and taped. Sandbag hills climb in courses of bags.
	 * Crease fields are the order itself: paper country folded along three sets of lines, the folds standing up as ridges, every
	 * field fenced. Under all of it lie rooms nobody opened, each with a sealed hatch over the shaft down to it.
	 */
	private static final class Sealed extends Land {
		private static final int BASE = 72;
		private static final int WATER = 62;
		private static final int FENCE = 48;
		private final BlockState paper = b("cc:finalorder_order_paper"), bag = b("cc:finalorder_sandbag"), board = b("cc:finalorder_taped_board"), wrap = b("cc:finalorder_shrinkwrap"),
			seal = b("cc:finalorder_stamped_seal"), bed = b("bedrock"), water = b("water"), air = b("air"), yellow = b("yellow_concrete"), black = b("black_concrete"),
			fenceX = b("birch_fence[east=true,west=true]"), fenceZ = b("birch_fence[north=true,south=true]"), fenceXZ = b("birch_fence[north=true,south=true,east=true,west=true]"),
			ladder = b("ladder[facing=north]"), lamp = b("lantern"), mud = b("packed_mud"), moss = b("moss_block"), fold = b("light_gray_concrete"), grey = b("light_gray_wool"),
			barrel = b("barrel[facing=up]"), glass = b("white_stained_glass"), log = b("oak_log[axis=y]"), leaves = b("oak_leaves[persistent=true]"), plank = b("spruce_planks"),
			wall = b("white_terracotta"), post = b("stripped_birch_log[axis=y]"), roof = b("smooth_stone_slab[type=top]"), red = b("red_concrete"), shelf = b("bookshelf"),
			hang = b("lantern[hanging=true]"), carpet = b("white_carpet"), crate = b("barrel[facing=north]");

		Sealed(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return WATER + 1;
		}

		/** Three sets of fold lines. Even folds stand up as ridges and odd ones sink as valleys. */
		private double creases(int x, int z) {
			return Math.min(70, ridgeOf(x + 40, 150, 34, 38) + ridgeOf(z - 30, 180, 30, 34) + ridgeOf(x + z, 270, 40, 30));
		}

		private double ridgeOf(int coord, int period, double width, double height) {
			double d = Math.abs(Math.floorMod(coord, period) - period / 2.0);
			double sign = (Math.floorDiv(coord, period) & 1) == 0 ? 1 : -0.45;
			return Math.max(0, 1 - d / width) * height * sign;
		}

		private boolean onFold(int x, int z) {
			return Math.abs(Math.floorMod(x + 40, 150) - 75) < 1 || Math.abs(Math.floorMod(z - 30, 180) - 90) < 1 || Math.abs(Math.floorMod(x + z, 270) - 135) < 1;
		}

		/** Everything one column needs to know about the ground there before any room is cut under it. */
		private final class Here {
			int kind;
			double edge;
			double h;
			boolean river;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 230);
				kind = (int) (cell.roll(1) * 4);
				edge = cell.edge();
				double blend = Noise.step(2, 46, cell.edge());
				double own = switch (kind) {
					case 0 -> BASE + 8 + 24 * Math.pow(Math.max(0, 0.5 + 0.5 * Noise.layers(seed ^ 21, x, z, 90, 3)), 1.3) + 0.35 * creases(x, z);
					case 1 -> {
						river = cell.edge() > 30 && Math.abs(Noise.at(seed ^ 11, x, z, 150)) < 0.1;
						yield BASE + 1 + Math.round(2 * Noise.at(seed ^ 13, x, z, 40));
					}
					case 2 -> {
						double raw = BASE + 10 + 70 * Math.pow(Math.max(0, 0.5 + 0.5 * Noise.layers(seed ^ 31, x, z, 120, 3)), 1.5) + 0.2 * creases(x, z);
						yield Math.floor(raw / 3) * 3 + 1;
					}
					default -> BASE + 2 + creases(x, z) + Noise.at(seed ^ 41, x, z, 20);
				};
				h = Noise.mix(BASE, own, blend);
			}

			int top() {
				return (int) Math.round(h);
			}
		}

		@Override
		public int surface(int x, int z) {
			return new Here(x, z).top();
		}

		@Override
		public int biome(int x, int z) {
			return (int) (Noise.cell(seed ^ 1, x, z, 230).roll(1) * 4);
		}

		/** Which of the rooms nobody opened lies under this column, or null: its middle and the height of its floor. */
		private int[] vault(int x, int z) {
			Noise.Cell v = Noise.cell(seed ^ 71, x, z, 96);
			if (v.roll(1) >= 0.4 || v.distance() > 6) {
				return null;
			}
			int cx = (int) Math.round(v.x()), cz = (int) Math.round(v.z());
			Here centre = new Here(cx, cz);
			if (centre.kind == 1 || centre.edge < 20) {
				return null;
			}
			return new int[] {cx, cz, centre.top() - 14};
		}

		private boolean gap(long salt, int along, int line) {
			int at = Math.floorMod(along, FENCE);
			int off = 8 + (int) (Noise.unit(Noise.hash(seed ^ salt, Math.floorDiv(along, FENCE), line)) * 30);
			return at >= off && at < off + 3;
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			int top = h.top();
			c.set(c.minY, bed);
			for (int y = c.minY + 1; y <= top; y++) {
				int s = Math.floorMod(y * 3 + (int) (c.x * 0.2 + c.z * 0.13), 17);
				c.set(y, s < 3 ? paper : s < 6 ? board : bag);
			}
			switch (h.kind) {
				case 0 -> {
					c.fill(top - 2, top - 1, wrap);
					c.set(top, Noise.at(seed ^ 22, c.x, c.z, 16) > 0.35 ? moss : wrap);
				}
				case 1 -> {
					c.fill(top - 3, top - 1, mud);
					if (h.river) {
						// A river under a deck of boards. The water is five deep with air between it and the boards.
						c.fill(WATER - 4, top - 1, air);
						c.fill(WATER - 4, WATER, water);
						c.set(WATER - 5, mud);
						c.set(top, deck(c.x, c.z));
						if (hatch(c.x, c.z)) {
							c.set(top, seal);
						}
					} else {
						c.set(top, mud);
					}
				}
				case 2 -> {
					for (int y = top - 7; y <= top; y++) {
						c.set(y, Math.floorMod(y, 3) == 0 ? grey : bag);
					}
				}
				default -> {
					c.fill(top - 3, top - 1, paper);
					c.set(top, onFold(c.x, c.z) ? fold : paper);
					if (h.edge > 36 && !onFold(c.x, c.z)) {
						int fx = Math.floorMod(c.x, FENCE), fz = Math.floorMod(c.z, FENCE);
						boolean alongX = fz == 0 && !gap(61, c.x, Math.floorDiv(c.z, FENCE));
						boolean alongZ = fx == 0 && !gap(62, c.z, Math.floorDiv(c.x, FENCE));
						if (alongX || alongZ) {
							BlockState fence = alongX && alongZ ? fenceXZ : alongX ? fenceX : fenceZ;
							c.set(top + 1, fence);
							c.set(top + 2, fence);
						}
					}
				}
			}
			int[] room = h.kind == 1 ? null : vault(c.x, c.z);
			if (room != null) {
				cutRoom(c, top, room[2], c.x - room[0], c.z - room[1]);
			}
		}

		/** Boards laid over the water, with a band of hazard tape wound across it now and then. */
		private BlockState deck(int x, int z) {
			if (Math.floorMod(x + 2 * z, 60) < 12) {
				return Math.floorMod(x + z, 4) < 2 ? yellow : black;
			}
			return board;
		}

		/** A hatch of seals the size of three by three over the river, where a slow grid says there is one. */
		private boolean hatch(int x, int z) {
			int gx = Math.floorDiv(x, 70), gz = Math.floorDiv(z, 70);
			if (Noise.unit(Noise.hash(seed ^ 81, gx, gz)) > 0.55) {
				return false;
			}
			int cx = gx * 70 + 10 + (int) (Noise.unit(Noise.hash(seed ^ 82, gx, gz)) * 50), cz = gz * 70 + 10 + (int) (Noise.unit(Noise.hash(seed ^ 83, gx, gz)) * 50);
			return Math.abs(x - cx) <= 1 && Math.abs(z - cz) <= 1 && new Here(cx, cz).river;
		}

		/** A shaft under a three by three hatch of seals, a ladder down it and a room of boards and barrels at the bottom. */
		private void cutRoom(Column c, int top, int floor, int dx, int dz) {
			int ax = Math.abs(dx), az = Math.abs(dz);
			if (ax <= 1 && az <= 1) {
				c.fill(floor + 1, top - 1, air);
				c.set(top, seal);
				if (dx == 0 && dz == 1) {
					for (int y = floor + 5; y < top; y++) {
						c.set(y, ladder);
					}
				}
				c.fill(floor + 1, floor + 2, bag);
			}
			if (ax <= 4 && az <= 4) {
				c.set(floor, board);
				boolean rim = ax == 4 || az == 4;
				if (rim) {
					c.fill(floor + 1, floor + 5, board);
				} else {
					boolean shaft = ax <= 1 && az <= 1;
					c.fill(shaft ? floor + 3 : floor + 1, floor + 4, air);
					if (!shaft) {
						c.set(floor + 5, board);
					}
					if (ax == 3 && az != 3 && az % 2 == 0) {
						c.set(floor + 1, barrel);
					}
					if (ax == 3 && az == 3) {
						c.set(floor + 1, lamp);
					}
				}
			}
		}

		@Override
		public void dress(Dresser d) {
			// Wrapped wood: trees sealed in plastic with tape round the trunk, tape posts and now and then a sealed shed.
			d.scatter(2.2, 0, (x, y, z) -> wrappedTree(d, x, y, z));
			d.scatter(0.6, 0, (x, y, z) -> d.post(x, y, z, 4, Math.floorMod(x + z, 2) == 0 ? yellow : black));
			d.scatter(0.07, 0, (x, y, z) -> shed(d, x, y, z, wall, roof, post, 1));
			// Boarded river: stacked crates, boardwalk arches and the odd hut on the bank.
			d.scatter(0.5, 1, (x, y, z) -> d.blob(x, y + 1, z, d.range(2.0, 3.5), 1.8, d.range(2.0, 3.0), 0.3, false, crate));
			d.scatter(0.18, 1, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(10.0, 14.0), d.range(5.0, 8.0), 0.8, plank));
			d.scatter(0.06, 1, (x, y, z) -> shed(d, x, y, z, wall, roof, post, 1));
			// Sandbag hills: dug in bunkers and low walls of bags.
			d.scatter(0.12, 2, (x, y, z) -> shed(d, x, y, z, bag, bag, bag, 0));
			d.scatter(0.9, 2, (x, y, z) -> d.blob(x, y, z, d.range(3.0, 6.0), 1.6, d.range(1.5, 2.5), 0.2, false, bag));
			// Crease fields: sealed sheds in the fenced fields and loose pages lying about.
			d.scatter(0.14, 3, (x, y, z) -> shed(d, x, y, z, wall, roof, post, 1));
			d.scatter(1.4, 3, (x, y, z) -> d.disc(x, y, z, d.range(1.5, 2.6), true, carpet));
			d.scatter(0.5, 3, (x, y, z) -> d.post(x, y, z, 3, yellow));
		}

		private void wrappedTree(Dresser d, int x, int y, int z) {
			int trunk = d.range(7, 13);
			double crown = d.range(3.0, 4.6);
			for (int i = 0; i < trunk; i++) {
				d.set(x, y + i, z, log);
				for (int dx = -1; dx <= 1; dx++) {
					for (int dz = -1; dz <= 1; dz++) {
						if (dx != 0 || dz != 0) {
							d.set(x + dx, y + i, z + dz, i % 3 == 1 ? (((dx + dz) & 1) == 0 ? yellow : black) : glass);
						}
					}
				}
			}
			d.blob(x, y + trunk, z, crown - 1.2, crown - 1.5, crown - 1.2, 0.3, true, leaves);
			d.blob(x, y + trunk, z, crown, crown - 0.4, crown, 0.2, true, glass);
		}

		/**
		 * A shed seven wide with its door in the south wall. The tape across the door is on the inside: the seals stand a block behind
		 * the doorway, in the room, with the stores shelved behind them.
		 */
		private void shed(Dresser d, int x, int y, int z, BlockState walls, BlockState lid, BlockState corner, int light) {
			int f = y - 1;
			for (int dx = -3; dx <= 3; dx++) {
				for (int dz = -3; dz <= 3; dz++) {
					for (int k = 1; k <= 5; k++) {
						d.set(x + dx, f - k, z + dz, board);
					}
					d.set(x + dx, f, z + dz, plank);
					boolean edge = Math.abs(dx) == 3 || Math.abs(dz) == 3;
					boolean cornerBlock = Math.abs(dx) == 3 && Math.abs(dz) == 3;
					for (int k = 1; k <= 4; k++) {
						d.set(x + dx, f + k, z + dz, edge ? (cornerBlock ? corner : walls) : air);
					}
					d.set(x + dx, f + 5, z + dz, lid);
				}
			}
			for (int k = 1; k <= 2; k++) {
				d.set(x, f + k, z + 3, air);
				for (int dx = -1; dx <= 1; dx++) {
					d.set(x + dx, f + k, z + 2, seal);
				}
			}
			d.set(x, f + 3, z + 3, air);
			for (int dx = -1; dx <= 1; dx++) {
				d.set(x + dx, f + 3, z + 3, Math.floorMod(dx, 2) == 0 ? yellow : black);
			}
			d.set(x, f + 3, z + 3, yellow);
			d.set(x + 2, f + 2, z + 3, red);
			d.set(x + 2, f + 3, z + 3, red);
			d.set(x + 2, f + 1, z + 3, red);
			d.set(x + 1, f + 2, z + 3, red);
			d.set(x + 3, f + 2, z + 3, red);
			for (int dx = -2; dx <= 2; dx++) {
				d.set(x + dx, f + 1, z - 2, barrel);
				d.set(x + dx, f + 2, z - 2, dx % 2 == 0 ? shelf : air);
			}
			d.set(x, f + 4, z, hang);
			if (light > 0) {
				d.set(x - 2, f + 1, z + 1, lamp);
			}
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> {
			MENDS.clear();
			ticker = null;
		});
		kit.block("finalorder_order_paper", "Order Paper", 0.8, 0, "Heavy paper, folded once and then folded again. The folds are where it is thinnest.");
		kit.block("finalorder_sandbag", "Sandbag", 0.9, 0, "Filled to the line and tied. Every bag is the same weight to the gram.");
		kit.block("finalorder_taped_board", "Taped Board", 1.2, 0, "Plank with a strip of tape down it. The tape is not holding anything on.");
		kit.block("finalorder_shrinkwrap", "Shrinkwrap", 0.6, 0, "It was pulled tight and then it was heated. It will not be pulled any tighter.");
		kit.block(SEAL, "Stamped Seal", 1.4, 0, "Tape across and a stamp on the tape. Cut it and the copy will see what you have done.");
		kit.ore("finalorder_stampite", "Stampite", 0, -30, 140, 0, Items.PAPER, "Ink that set in the shape of the stamp. The ring is always a little off true.");
		kit.ore("finalorder_tapegold", "Tapegold", 1, -40, 130, 0, Items.GOLD_NUGGET, "Yellow, with black down the middle. It is not gold. Nobody has told it.");
		kit.ore("finalorder_sandbag_clay", "Sandbag Clay", 2, -64, 70, 1, Items.CLAY_BALL, "What the bags were filled from. It is packed so hard that it has no sand left in it.");
		kit.ore("finalorder_wrapglass", "Wrapglass", 3, -64, 20, 2, Items.GLASS_BOTTLE, "Wrap that cooled past the point of being wrap. It is clear and it keeps what it covers.");
		kit.part("finalorder_flourish", "Flourish", Items.INK_SAC, "The loop at the end of a signature, lifted off the page. The ink is still wet.");

		kit.armour("finalorder_sealplate", "Sealplate", new String[] {"Slot Box", "Stamped Plate", "Taped Greaves", "Sealed Boots"}, 0xE8B820, 1.0,
				"Plate wound round and round with hazard tape. The chest carries a stamp pressed in until it stayed. The helmet is a box with one slot to see through.", DEFENSE, 60, HEALTH, 30)
			.two("Wound. +45 Defense and +30 Health.", DEFENSE, 45, HEALTH, 30)
			.four("Seated: stand still for three seconds and the plates seat, giving 90 more Defense until you move. Every seal you cut mends 6% of your health. Tape Over: a hit after fourteen quiet seconds binds everything within five blocks, slowing it for four seconds and cutting it for 150.", STRENGTH, 40)
			.always(player -> {
				if (Gear.setForm(player, "finalorder_sealplate") > 0 && still(player, 60)) {
					act.buff(player, "finalorder_seated", 1.5, DEFENSE, 90);
				}
			})
			.on(1, Kit.onHurt("Tape Over", 14, "With the whole set worn, a hit after fourteen quiet seconds binds everything within five blocks: slowed for four seconds and cut for 150.", (player, attacker) -> {
				if (Gear.setForm(player, "finalorder_sealplate") <= 0) {
					return;
				}
				Vec3 at = player.position();
				Gear.nearby(player.level(), at, 5, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 150);
					Acts.effect(each, MobEffects.SLOWNESS, 4, 3);
				});
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 5, ParticleTypes.CLOUD, 40);
				Acts.sound(player, "entity.sheep.shear", 1.4, 1.2);
			})).make();

		kit.gear("finalorder_seal_cutter", "Seal Cutter", ItemKind.SWORD, true, "A long snap-off blade scored in segments. It has never been used past the third score. It is a matter of principle.",
			List.of(Kit.click("Cut Along", 60, 8, "Two cuts at once. A long cut runs eight blocks ahead for 250 and a short crosscut five blocks out for 190 slows what it hits for three seconds.", player -> {
				Vec3 look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				Vec3 at = player.position();
				lane(player.level(), at, look, 8, 1.6, Gear.enemies(player)).forEach(each -> act.strike(player, each, 250));
				Vec3 cross = at.add(look.scale(5));
				Gear.nearby(player.level(), cross, 3.4, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 190);
					Acts.effect(each, MobEffects.SLOWNESS, 3, 3);
				});
				Beam.fire(player.level(), at.add(0, 1, 0).add(look.scale(0.5)), at.add(0, 1, 0).add(look.scale(8)), new Beam.Options(0xE8E8F0, 0.3f, 8, true));
				Beam.fire(player.level(), cross.add(look.z * 3.4, 1, -look.x * 3.4), cross.add(-look.z * 3.4, 1, look.x * 3.4), new Beam.Options(TAPE, 0.3f, 8, true));
				Acts.sound(player, "item.trident.throw", 1.2, 1.5);
			})), DAMAGE, 210, STRENGTH, 85, CRIT_CHANCE, 15, CRIT_DAMAGE, 50, SPEED, 6);
		kit.gear("finalorder_box_cutter", "Box Cutter", ItemKind.DAGGER, false, "A yellow case with the blade out one notch. It has been out one notch the whole time.",
			List.of(Kit.onHit("Dotted Line", 0, "Every third hit cuts a dotted line straight through the target and on for six blocks. Everything on the line is cut for 170, one dash at a time.", (player, target) -> {
				int n = CUTS.merge(player.getUUID(), 1, Integer::sum);
				if (n >= 3) {
					CUTS.put(player.getUUID(), 0);
					Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(player.position()));
					List<LivingEntity> line = lane(player.level(), target.position().subtract(way.scale(1)), way, 7, 1.2, Gear.enemies(player));
					for (int i = 0; i < line.size(); i++) {
						LivingEntity each = line.get(i);
						Tasks.later(i * 2, () -> act.strike(player, each, 170));
					}
					Acts.sound(player, "entity.sheep.shear", 1.2, 1.3);
				}
			})), DAMAGE, 148, STRENGTH, 65, CRIT_CHANCE, 25, CRIT_DAMAGE, 70, SPEED, 14);
		kit.gear("finalorder_rubber_stamp", "Rubber Stamp", ItemKind.MACE, false, "The handle is worn smooth. The pad is fresh. It was inked this morning and nobody has been in.",
			List.of(Kit.click("Approved", 60, 10, "Marks a spot up to eight blocks ahead. A moment later the stamp lands: everything within three and a half blocks is cut for 270 and held where it stands for two seconds.", player -> {
				Vec3 at = Acts.aim(player, 8);
				act.blast(player, at, WAX, 3.5, 14, 270, hit -> {
					hold(hit, 40);
					Acts.sound(player, "block.anvil.land", 1.3, 0.6);
				});
			})), DAMAGE, 240, STRENGTH, 105, DEFENSE, 30);
		kit.gear("finalorder_tape_gun", "Tape Gun", ItemKind.STAFF, false, "A handle, a trigger and a roll of tape that has never once run out.",
			List.of(Kit.click("Strip", 70, 12, "A strip of tape lands on the spot you look at, up to fourteen blocks off. Everything within six blocks of it is pulled in, cut for 110 and slowed for three seconds.", player -> {
				Vec3 at = Acts.aim(player, 14);
				Beam.fire(player.level(), player.position().add(0, 1.2, 0), at.add(0, 0.5, 0), new Beam.Options(TAPE, 0.3f, 10, true));
				Gear.nearby(player.level(), at, 6, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 110);
					Acts.effect(each, MobEffects.SLOWNESS, 3, 3);
					if (!Gear.resistsControl(each)) {
						Vec3 in = at.subtract(each.position());
						Vec3 flat = new Vec3(in.x, 0, in.z).normalize();
						each.setDeltaMovement(flat.x * 0.9, 0.2, flat.z * 0.9);
						each.needsSync = true;
					}
				});
				Sfx.circle(player.level(), at.add(0, 0.4, 0), 6, ParticleTypes.CLOUD, 30);
				Acts.sound(player, "entity.sheep.shear", 1.4, 0.9);
			})), DAMAGE, 82, INTELLIGENCE, 228);
		kit.gear("finalorder_fountain_nib", "Fountain Nib", ItemKind.SPEAR, false, "A nib on a pen the length of a spear. It was filled with the good ink, which does not dry.",
			List.of(Kit.click("Sign", 55, 9, "Steps eight blocks ahead as one stroke. Everything within two blocks of the line you drew is cut for 230 and marked so that it glows for four seconds.", player -> {
				Vec3 from = player.position();
				if (!Acts.blink(player, 8)) {
					return;
				}
				Vec3 to = player.position();
				Vec3 way = com.civilcraft.slayer.Kit.flat(to.subtract(from));
				lane(player.level(), from, way, from.distanceTo(to) + 1, 2.2, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 230);
					Acts.effect(each, MobEffects.GLOWING, 4, 1);
				});
				Beam.fire(player.level(), from.add(0, 1, 0), to.add(0, 1, 0), new Beam.Options(INK, 0.4f, 16, true));
				Acts.sound(player, "item.trident.throw", 1.0, 1.9);
			})), DAMAGE, 182, STRENGTH, 88, SPEED, 10, CRIT_DAMAGE, 40);

		kit.tool(ItemKind.PICKAXE, "finalorder_prybar", "Prybar", "It opens things that were closed on purpose.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "finalorder_fire_axe", "Fire Axe", "It was behind glass. The glass had a label saying what to do and the label has gone brown.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "finalorder_bag_spade", "Bag Spade", "Square across the mouth so that every bag comes out the same size.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "finalorder_staple_puller", "Staple Puller", "A small claw for the ones that held the order to the board.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "finalorder_hose_reel", "Hose Reel", "Yards of flat hose on a drum. It lies where it is put and does not coil.", null, INTELLIGENCE, 20);

		kit.charm("finalorder_receipt", "Receipt", Items.PAPER, "Received, in full. The date is the day the order was signed.",
			"While you stand still you have 100 more Defense.", player -> {
				if (still(player, 40)) {
					act.buff(player, "finalorder_receipt", 1.5, DEFENSE, 100);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("finalorder_spare_roll", "Spare Roll", Items.DYE.yellow(), "A roll of tape with the end folded back for the next person. There is no next person.",
			"While you sneak you have 30 more Speed.", player -> {
				if (player.isShiftKeyDown()) {
					act.buff(player, "finalorder_spare_roll", 1, SPEED, 30);
				}
			}, HEALTH, 35, STRENGTH, 15);
		kit.food("finalorder_ration", "Emergency Ration", Items.BREAD, "A pressed brick of something. The wrapper says it keeps. It does.", "Eat",
			"Heals 40% of your health and gives 60 more Defense for 25 seconds.", 25, player -> {
				Acts.heal(player, 0.4);
				act.buff(player, "finalorder_ration", 25, DEFENSE, 60);
			}, "minecraft:bread", 1, "minecraft:paper", 1);
		kit.food("finalorder_sealed_flask", "Sealed Flask", Items.HONEY_BOTTLE, "The wax over the cork has a thumbprint in it that is not yours.", "Drink",
			"Heals 15% of your health and gives 30 more Speed and 40 more Strength for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.15);
				act.buff(player, "finalorder_sealed_flask", 30, SPEED, 30, STRENGTH, 40);
			}, "minecraft:glass_bottle", 1, "minecraft:sugar", 1);
		kit.odd("finalorder_spare_stamp", "Spare Stamp", Items.STICK, "APPROVED, in red. Held up to the light the letters read the other way.",
			Kit.click("Struck Off", 50, 30, "Stamps the spot you look at, up to twelve blocks off. A moment later everything within five blocks is cut for 160 and weakened for three seconds.", player -> {
				Vec3 at = Acts.aim(player, 12);
				act.blast(player, at, WAX, 5, 12, 160, hit -> hit.forEach(each -> Acts.effect(each, MobEffects.WEAKNESS, 3, 2)));
				Acts.sound(player, "block.anvil.land", 1.2, 0.7);
			}));

		creatures(kit);
		site("finalorder_sealed_store", "The Sealed Store", 4, "finalorder_wrapped", "finalorder_wrapped", "finalorder_clerk");
		site("finalorder_boarded_weir", "The Boarded Weir", 3, "finalorder_clerk", "finalorder_clerk", "finalorder_wrapped");
		site("finalorder_sandbag_line", "The Sandbag Line", 3, "finalorder_wrapped", "finalorder_clerk", "finalorder_clerk");
		// Subject site, thin point and post are structures of their own: finalorder_the_order, finalorder_signature_hole, finalorder_post.
		kit.loot("finalorder_sealed_store", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("finalorder_ration", 1, 3, 0.6), Loot.rare("finalorder_receipt", 0.02));
		kit.loot("finalorder_boarded_weir", Loot.drop("minecraft:glass_bottle", 2, 6, 0.7), Loot.drop("finalorder_sealed_flask", 1, 2, 0.5), Loot.rare("finalorder_spare_roll", 0.02));
		kit.loot("finalorder_sandbag_line", Loot.drop("minecraft:iron_ingot", 3, 9, 0.6), Loot.drop("finalorder_ration", 1, 2, 0.5), Loot.rare("finalorder_spare_stamp", 0.01));
		kit.loot("finalorder_signing_room", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("finalorder_sealed_flask", 2, 4, 0.8));
		kit.loot("finalorder_the_order", Loot.drop("finalorder_spare_stamp", 1, 1, 1.0), Loot.drop("finalorder_ration", 2, 4, 0.8));
		kit.loot("finalorder_signature_hole", Loot.drop("minecraft:ink_sac", 3, 8, 0.7));
		kit.loot("finalorder_post", Loot.drop("finalorder_ration", 2, 4, 0.8), Loot.drop("finalorder_sealed_flask", 1, 3, 0.7));

		if (!listening) {
			listening = true;
			PlayerBlockBreakEvents.AFTER.register((world, player, pos, state, entity) -> {
				if (player instanceof ServerPlayer digger && world instanceof ServerLevel level && Copies.of(level) instanceof FinalOrder && state.getBlock() == seal()) {
					cut(digger, level, pos.immutable());
				}
			});
		}
	}

	private static net.minecraft.world.level.block.Block seal() {
		return Blk.of("cc:" + SEAL).getBlock();
	}

	/** True when somebody has not moved half a block for this many ticks. */
	private static boolean still(ServerPlayer player, int ticks) {
		long now = player.level().getGameTime();
		double[] s = STILL.computeIfAbsent(player.getUUID(), key -> new double[] {player.getX(), player.getY(), player.getZ(), now});
		if (player.distanceToSqr(s[0], s[1], s[2]) > 0.25) {
			s[0] = player.getX();
			s[1] = player.getY();
			s[2] = player.getZ();
			s[3] = now;
		}
		return now - s[3] >= ticks;
	}

	/** Enemies in a lane of the given length and half width that starts at a point and runs the way {@code look} points. */
	private static List<LivingEntity> lane(ServerLevel level, Vec3 at, Vec3 look, double length, double half, java.util.function.Predicate<LivingEntity> who) {
		return Gear.nearby(level, at, length + 3, who).stream().filter(each -> {
			Vec3 v = each.position().subtract(at);
			double along = v.x * look.x + v.z * look.z;
			double side = Math.abs(v.x * look.z - v.z * look.x);
			return along > -0.5 && along < length && side < half;
		}).toList();
	}

	/** Holds them where they stand: no sliding about for this many ticks. */
	private static void hold(List<LivingEntity> held, int ticks) {
		Tasks.Handle every = Tasks.every(4, () -> held.forEach(each -> {
			if (each.isAlive() && !Gear.resistsControl(each)) {
				each.setDeltaMovement(0, Math.min(0, each.getDeltaMovement().y), 0);
				each.needsSync = true;
			}
		}));
		Tasks.later(ticks, every::cancel);
	}

	/**
	 * A seal is cut. It pays what the order left behind it, counts against the copy's patience and goes on a list to be put back.
	 * Cut a few in a short while and the copy sends the one it keeps for the purpose. Looking away from the gap and then back at it
	 * finds it whole again with a stamp on it, and the stamp reads the name of whoever cut it.
	 */
	private static void cut(ServerPlayer player, ServerLevel level, BlockPos pos) {
		long now = Tasks.tick();
		long[] t = TALLY.computeIfAbsent(player.getUUID(), key -> new long[3]);
		t[0] = Math.max(0, t[0] - (now - t[1]) / 1800) + 1;
		t[1] = now;
		t[2]++;
		reward(player, level, pos);
		Notice.raise(player, FOR_SEAL);
		if (Gear.setForm(player, "finalorder_sealplate") > 0) {
			Acts.heal(player, 0.06);
		}
		Acts.sound(level, Vec3.atCenterOf(pos), "entity.sheep.shear", 1.2, 0.8);
		Sfx.burst(level, Vec3.atCenterOf(pos), ParticleTypes.POOF, 8, 0.5);
		Txt.actionBar(player, "&7Seals cut: &f" + t[2]);
		if (!player.isCreative() && t[0] >= 3 && t[0] % 2 == 1) {
			sendSealer(player, level);
		}
		MENDS.add(new Mend(level, pos, player.getUUID(), player.getName().getString(), now, now + 20 * (150 + level.getRandom().nextInt(150))));
		if (ticker == null) {
			ticker = Tasks.every(10, FinalOrder::mend);
		}
	}

	/** What was behind it: stores, kit or a room's worth, by where it stood. */
	private static void reward(ServerPlayer player, ServerLevel level, BlockPos pos) {
		var random = level.getRandom();
		int kind = (int) (Noise.unit(Noise.hash(level.getSeed(), pos.getX(), pos.getY(), pos.getZ())) * 3);
		if (kind == 0) {
			Gathering.give(player, CustomItems.stack("finalorder_ration", 1 + random.nextInt(2)));
			if (random.nextInt(3) == 0) {
				Gathering.give(player, CustomItems.stack("finalorder_sealed_flask", 1));
			}
		} else if (kind == 1) {
			Gathering.give(player, CustomItems.stack("raw_finalorder_stampite", 1 + random.nextInt(3)));
			if (random.nextInt(2) == 0) {
				Gathering.give(player, CustomItems.stack("raw_finalorder_tapegold", 1 + random.nextInt(2)));
			}
			if (random.nextInt(5) == 0) {
				Gathering.give(player, CustomItems.stack("raw_finalorder_sandbag_clay", 1 + random.nextInt(2)));
			}
		} else {
			Gathering.give(player, new ItemStack(Items.IRON_INGOT, 2 + random.nextInt(4)));
			Gathering.give(player, new ItemStack(Items.GOLD_INGOT, 1 + random.nextInt(3)));
			if (random.nextInt(8) == 0) {
				Gathering.give(player, CustomItems.stack("raw_finalorder_wrapglass", 1));
			}
		}
		if (random.nextInt(25) == 0) {
			Gathering.give(player, CustomItems.stack(new String[] {"finalorder_receipt", "finalorder_spare_roll", "finalorder_spare_stamp"}[random.nextInt(3)], 1));
		}
	}

	/** The copy's own hunter, put behind somebody who has been cutting. */
	private static void sendSealer(ServerPlayer player, ServerLevel level) {
		Copy copy = Copies.of(level);
		if (sealer == null || copy == null) {
			return;
		}
		Vec3 look = player.getLookAngle();
		Vec3 back = new Vec3(-look.x, 0, -look.z).normalize();
		for (int attempt = 0; attempt < 6; attempt++) {
			double turn = (attempt - 2) * 0.35, cos = Math.cos(turn), sin = Math.sin(turn);
			double dx = back.x * cos - back.z * sin, dz = back.x * sin + back.z * cos;
			int x = (int) Math.floor(player.getX() + dx * (18 - attempt)), z = (int) Math.floor(player.getZ() + dz * (18 - attempt));
			if (!level.hasChunk(x >> 4, z >> 4)) {
				continue;
			}
			int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
			int mobLevel = Math.max(1, copy.mobLevel() + level.getRandom().nextInt(5) - 2);
			Mob mob = Mobs.spawnConfigured(sealer, level, Vec3.atBottomCenterOf(new BlockPos(x, y, z)), mobLevel, 4, MobTiers.maxHp(sealer.maxHp(), mobLevel, 4) * 4, sealer.damage(), sealer.scale());
			mob.addTag(LOCAL_TAG);
			mob.addTag(HUNTER_TAG);
			mob.setTarget(player);
			Txt.send(player, "&7Somebody has noticed the gap.");
			return;
		}
	}

	/** Every half second: puts cut seals back when their time is up, or at once when somebody looks away and then back. */
	private static void mend() {
		long now = Tasks.tick();
		for (Iterator<Mend> it = MENDS.iterator(); it.hasNext();) {
			Mend m = it.next();
			if (!m.level.hasChunk(m.pos.getX() >> 4, m.pos.getZ() >> 4)) {
				if (now >= m.due && ++m.tries > 8) {
					it.remove();
				}
				continue;
			}
			if (!m.level.getBlockState(m.pos).isAir()) {
				it.remove();
				continue;
			}
			ServerPlayer cutter = m.level.getServer().getPlayerList().getPlayer(m.who);
			Vec3 centre = Vec3.atCenterOf(m.pos);
			boolean near = false;
			for (ServerPlayer each : m.level.players()) {
				near |= each.position().distanceToSqr(centre) < 9;
			}
			boolean looked = false;
			if (cutter != null && cutter.level() == m.level) {
				Vec3 to = centre.subtract(cutter.getEyePosition());
				double d = to.length();
				double dot = d < 0.1 ? 1 : cutter.getLookAngle().dot(to.scale(1 / d));
				if (d > 8 && dot < -0.1) {
					m.away = true;
				}
				looked = m.away && d > 6 && d < 60 && dot > 0.8 && now - m.cutAt > 60;
			}
			if (near) {
				continue;
			}
			if (looked || now >= m.due) {
				m.level.setBlock(m.pos, seal().defaultBlockState(), 3);
				Acts.sound(m.level, centre, "block.anvil.land", 1.0, 0.6);
				if (looked) {
					Txt.send(cutter, "&7It is whole again. The stamp on it reads &f" + m.name + "&7.");
				}
				it.remove();
			}
		}
		if (MENDS.isEmpty() && ticker != null) {
			ticker.cancel();
			ticker = null;
		}
	}

	private void creatures(Kit kit) {
		wrapped = kit.creature(MobType.define("finalorder_wrapped", EntityTypes.ZOMBIE).name("Wrapped").hp(26).speed(0.85).every(80, mob -> {
			// It marks the ground under you and binds whatever is still there when the mark closes. Walk out.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 121) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 2.4, 30, TAPE).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 2.4) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.05).knockback(0));
						Acts.effect(player, MobEffects.SLOWNESS, 4, 3);
					}
				});
				Acts.sound(mob, "entity.sheep.shear", 1.2, 1.5);
			}
		}), Look.suit("finalorder_wrapped").withHead());
		clerk = kit.creature(MobType.define("finalorder_clerk", EntityTypes.ZOMBIE).name("Clerk").hp(30).speed(0.95).every(100, mob -> {
			// Three stamps come down one after another in a line that runs away from it. Keep moving the same way.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 9 && player.distanceToSqr(mob) < 289) {
				Vec3 gap = player.position().subtract(mob.position());
				Vec3 way = new Vec3(gap.x, 0, gap.z).normalize();
				for (int i = 0; i < 3; i++) {
					Vec3 at = player.position().add(way.scale(i * 3.2));
					Telegraph.circle((ServerLevel) mob.level(), at, 2.2, 26 + i * 14, WAX).onFire(() -> {
						if (player.isAlive() && player.position().distanceTo(at) <= 2.2) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0));
							Acts.effect(player, MobEffects.SLOWNESS, 2, 2);
						}
					});
				}
				Acts.sound(mob, "block.anvil.land", 1.0, 0.8);
			}
		}), Look.suit("finalorder_clerk").withHead());
		sealer = kit.creature(MobType.define("finalorder_sealer", EntityTypes.VINDICATOR).name("Sealer").hp(46).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:iron_axe").every(70, mob -> {
				// It lays a strip of tape from itself to you. Whatever the strip is on when it goes tight is hauled in.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 36 && player.distanceToSqr(mob) < 324) {
					Vec3 from = mob.position();
					Telegraph strip = Telegraph.line((ServerLevel) mob.level(), from, player.position(), 1.6, 34, TAPE);
					strip.onFire(() -> {
						if (player.isAlive() && strip.contains(player.position())) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0));
							Vec3 haul = from.subtract(player.position());
							Vec3 flat = new Vec3(haul.x, 0, haul.z).normalize();
							player.setDeltaMovement(flat.x * 1.3, 0.3, flat.z * 1.3);
							player.needsSync = true;
						}
					});
					Acts.sound(mob, "entity.sheep.shear", 1.2, 0.8);
				}
			}), Look.suit("finalorder_sealer").withHead());
		local(wrapped, 6);
		local(clerk, 4);
		hunter(sealer);
		body = kit.creature(CopyBoss.body("finalorder_signature", "The Last Signature", EntityTypes.ZOMBIE, 2.6), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new TheLastSignature(this, level, centre, participants);
	}

	/**
	 * The Last Signature: the signing of the order, standing up. It stamps, underlines, lays tape across the room in strips, holds
	 * people on a stamp they cannot step off once it forms, and past half health it folds the room along two creases and reads the
	 * order out in rings. Nothing it does is quick. All of it is final.
	 */
	private static final class TheLastSignature extends CopyBoss {
		TheLastSignature(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("finalorder_receipt", 0.06), rare("finalorder_spare_roll", 0.06));
			basicAttack(pct(9), 1.6);
			move(circles("Stamp", WAX, 3.4, 14, Blk.of("minecraft:red_concrete"), target -> {
				List<Vec3> spots = round(target.position(), 3, 5, boss().getRandom().nextDouble() * 6);
				spots.add(target.position());
				return spots;
			}), 1.5, 9);
			move(lanes("Underline", INK, 2.2, 13, target -> {
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(boss().position()));
				return List.of(boss().position(), boss().position().add(way.scale(28)));
			}), 1.4, 8);
			move(tape(), 1.6, 12);
			move(holdStill(), 1.4, 14);
			move(crease().fromPhase(2), 1.8, 18);
			move(readAloud().fromPhase(2), 2.0, 24);
			phase(0.6, () -> {
				say("&7Somebody signs it again underneath.");
				call(clerk, 2, 9);
			});
			phase(0.3, () -> {
				say("&7The tape comes off the door. It was on the inside.");
				call(wrapped, 2, 9);
			});
		}

		/** Three strips of tape across the whole room one after another. Whatever is under one when it goes is slowed to a crawl. */
		private Move tape() {
			return Move.of("Tape Across", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double turn = boss().getRandom().nextDouble() * Math.PI;
				Vec3 along = new Vec3(Math.cos(turn), 0, Math.sin(turn));
				Vec3 across = new Vec3(-along.z, 0, along.x);
				for (int i = 0; i < 3; i++) {
					Vec3 mid = at.add(across.scale((i - 1) * 9));
					Vec3 from = mid.add(along.scale(-26)), to = mid.add(along.scale(26));
					Telegraph mark = Telegraph.line(level(), from, to, 3.0, windup + i * 16, TAPE);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(12), 0.4, from);
						for (ServerPlayer each : present()) {
							if (mark.contains(each.position())) {
								Acts.effect(each, MobEffects.SLOWNESS, 3, 4);
							}
						}
						Acts.sound(boss(), "entity.sheep.shear", 2, 0.7);
					});
				}
			});
		}

		/** A stamp forms under everybody. Leave it before it finishes and nothing happens. Be on it when it lands and you cannot step off for a moment. */
		private Move holdStill() {
			return Move.of("Hold Still", (fight, target, windup) -> {
				for (Vec3 at : everyone()) {
					Telegraph mark = Telegraph.circle(level(), at, 2.6, windup, WAX);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(10), 0.0, at);
						for (ServerPlayer each : present()) {
							if (mark.contains(each.position())) {
								Acts.effect(each, MobEffects.SLOWNESS, 2.5, 7);
								Acts.sound(each, "block.anvil.land", 1.4, 0.5);
							}
						}
					});
				}
			});
		}

		/** The room is folded along two lines, one a moment after the other and square to it. */
		private Move crease() {
			return Move.of("Crease", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double turn = boss().getRandom().nextDouble() * Math.PI;
				for (int i = 0; i < 2; i++) {
					double a = turn + i * Math.PI / 2;
					Vec3 along = new Vec3(Math.cos(a), 0, Math.sin(a));
					Vec3 from = at.add(along.scale(-30)), to = at.add(along.scale(30));
					Telegraph mark = Telegraph.line(level(), from, to, 5.0, windup + i * 24, INK);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(20), 0.9, at);
						Sfx.burst(level(), at.add(0, 1, 0), ParticleTypes.POOF, 30, 6);
						Acts.sound(boss(), "item.book.page_turn", 3, 0.5);
					});
				}
			});
		}

		/** The order is read out in two rings. Stand in the band between them. */
		private Move readAloud() {
			return Move.of("Read Aloud", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Telegraph outer = Telegraph.ring(level(), at, 10, 34, windup, WAX);
				Telegraph inner = Telegraph.circle(level(), at, 6, windup + 30, INK);
				Acts.sound(boss(), "block.bell.resonate", 3, 0.5);
				fight.mark(outer, () -> fight.hit(outer, pct(24), 0.6, at));
				fight.mark(inner, () -> {
					fight.hit(inner, pct(24), 0.8, at);
					Acts.sound(boss(), "block.anvil.land", 3, 0.4);
				});
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState ink = Blk.of("black_concrete"), page = Blk.of("white_concrete"), wax = Blk.of("red_concrete"), tape = Blk.of("yellow_concrete"), grey = Blk.of("light_gray_concrete");
			Body figure = Body.on(boss())
				.block(ink, 0, 0.3, 0, 3.6f, 0.6f, 2.2f).block(ink, 1.9, 0.3, 0.9, 1.6f, 0.6f, 1.0f).block(ink, -1.8, 0.3, -0.8, 1.4f, 0.6f, 0.9f)
				.block(ink, 0, 2.2, 0, 1.3f, 3.6f, 1.3f).block(ink, 0.5, 4.8, 0.1, 1.2f, 1.8f, 1.2f).block(ink, 0.1, 6.6, 0, 1.1f, 1.8f, 1.1f)
				.block(page, 0, 2.6, 0.95, 3.2f, 3.6f, 0.3f).block(page, 0, 2.8, -0.95, 3.2f, 3.4f, 0.3f).block(grey, 0, 2.6, 1.12, 2.6f, 0.3f, 0.08f).block(grey, 0, 3.4, 1.12, 2.8f, 0.3f, 0.08f)
				.block(tape, 0, 3.4, 0, 1.7f, 0.4f, 1.7f).block(wax, 0, 4.4, 0.66, 1.0f, 1.0f, 0.15f)
				.block(page, 0.1, 7.9, 0, 1.6f, 1.6f, 1.6f).block(ink, -0.35, 8.0, 0.82, 0.3f, 0.25f, 0.1f).block(ink, 0.55, 8.0, 0.82, 0.3f, 0.25f, 0.1f).block(ink, 0.1, 7.4, 0.82, 0.7f, 0.12f, 0.1f)
				.block(ink, 2.3, 5.0, 0.3, 2.6f, 0.4f, 0.4f).block(ink, 3.9, 4.5, 0.3, 0.3f, 1.6f, 0.3f).block(wax, 3.9, 3.6, 0.3, 0.2f, 0.3f, 0.2f)
				.block(ink, -2.0, 6.4, 0.2, 2.2f, 0.4f, 0.4f).block(ink, -3.0, 7.0, 0.2, 0.4f, 1.4f, 0.4f).block(ink, -2.4, 7.7, 0.2, 1.2f, 0.4f, 0.4f);
			figure.start();
			onCleanup(figure::stop);
		}
	}
}
