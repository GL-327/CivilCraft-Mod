package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.gather.Gathering;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.mobs.Loot;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.boss.Move;
import com.civilcraft.mobs.look.Look;
import com.civilcraft.slayer.Body;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Telegraph;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import com.civilcraft.world.copies.Kit;
import com.civilcraft.world.copies.Letter;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.LevelResource;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/**
 * Copy E5, Numbered. Subject: the count of D-5. Everything is tagged and counted. Fence posts run to the horizon in order, tally marks are cut
 * into the hillsides in fives, the fields are ruled in squares and the canyons are laid in rolls. Count anything twice and there is one more.
 * The one thing only this copy does is to mine in order: every ore block has a number and a vein mined in the order of its numbers pays more
 * with each block. Break the order and the count starts again. The best runs are kept in a ledger that the hand counter reads out.
 */
public final class Numbered extends Copy {
	private static final String[] PARTS = {"tally_hills", "fence_flats", "ledger_fields", "roll_canyons"};
	private static final int BUFF = 0xE8D8A0;
	private static final int SLATE = 0x4A5E78;
	private static final int RED = 0xC8503C;
	private static final int CHALK = 0xF0F0E8;
	/** Each person's last number mined and the length of the run they are on. */
	private static final Map<UUID, int[]> RUN = new HashMap<>();
	private static final Map<UUID, Integer> BEST = new HashMap<>();
	private static final Map<UUID, String> NAMES = new HashMap<>();
	private static final Map<UUID, Integer> NOTCHES = new HashMap<>();
	private static final Map<UUID, UUID> CLIPPED = new HashMap<>();
	private static final Map<UUID, Long> CLIPPED_AT = new HashMap<>();
	/** Added to every number at once now and then. */
	private static int shift;
	private static boolean listening;
	private static boolean loaded;
	private static Acts acts;
	private static MobType tagged;
	private static MobType spare;
	private static MobType oneMore;
	private static MobType body;

	public Numbered() {
		super(Letter.E, 5, "Numbered", 0xB8A878);
	}

	@Override
	public String subject() {
		return "the count of D-5, last figure not recorded";
	}

	@Override
	public String subjectPlace() {
		return "numbered_the_count";
	}

	@Override
	public String thinPointPlace() {
		return "numbered_counter_hole";
	}

	@Override
	public String postPlace() {
		return "numbered_post";
	}

	@Override
	public String arrival() {
		return "Reading: 1. Then 2. Then one more than that.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:numbered_ruled_stone", "cc:numbered_board", "cc:numbered_chalk");
	}

	@Override
	public String bossPlace() {
		return "numbered_roll_room";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Count(seed);
	}

	// counting in order

	/** The number on an ore block, 1 to 9. It climbs by one a block along x, two up and three along z, and now and then everything goes up at once. */
	private static int number(BlockPos at) {
		return 1 + Math.floorMod(at.getX() + 2 * at.getY() + 3 * at.getZ() + shift, 9);
	}

	private Ore oreAt(ServerLevel level, BlockPos at) {
		String path = BuiltInRegistries.BLOCK.getKey(level.getBlockState(at).getBlock()).getPath();
		for (Ore ore : ores()) {
			if (ore.blockId().equals(path)) {
				return ore;
			}
		}
		return null;
	}

	/**
	 * Each block mined is the next number up and pays one more than the last, to nine. The same number twice is one more again. Anything else
	 * ends the run and starts it again, from one.
	 */
	private static void counted(ServerPlayer player, ServerLevel level, BlockPos at, Ore ore) {
		load(level);
		int n = number(at);
		int[] run = RUN.computeIfAbsent(player.getUUID(), key -> new int[2]);
		int extra;
		String line;
		if (run[0] > 0 && n == run[0]) {
			extra = 1;
			line = "&7Counted twice. One more.";
		} else if (n == run[0] % 9 + 1) {
			run[0] = n;
			run[1]++;
			extra = (Math.min(run[1], 9) + 1) / 2;
			line = "&aNo. " + n + ". Run " + run[1] + ". Next is " + (n % 9 + 1) + ".";
		} else {
			if (run[1] > 1) {
				finish(player, level, run[1]);
			}
			run[0] = n == 1 ? 1 : 0;
			run[1] = n == 1 ? 1 : 0;
			extra = n == 1 ? 1 : 0;
			line = n == 1 ? "&7The count starts again. No. 1. Next is 2." : "&7No. " + n + ". Out of order. The count starts again. It wants a 1.";
		}
		if (run[1] > BEST.getOrDefault(player.getUUID(), 0)) {
			finish(player, level, run[1]);
		}
		if (extra > 0) {
			Gathering.give(player, CustomItems.stack(ore.rawId(), extra));
		}
		Txt.actionBar(player, line);
		Acts.sound(player, "block.note_block.pling", 0.6, 0.6 + n * 0.1);
	}

	private static void finish(ServerPlayer player, ServerLevel level, int length) {
		if (length > BEST.getOrDefault(player.getUUID(), 0)) {
			BEST.put(player.getUUID(), length);
			NAMES.put(player.getUUID(), player.getGameProfile().name());
			save(level);
		}
	}

	private static Path ledger(ServerLevel level) {
		return level.getServer().getWorldPath(LevelResource.ROOT).resolve("civilcraft").resolve("numbered_roll.txt");
	}

	private static void load(ServerLevel level) {
		if (loaded) {
			return;
		}
		loaded = true;
		try {
			Path file = ledger(level);
			if (Files.exists(file)) {
				for (String row : Files.readAllLines(file)) {
					String[] part = row.split("\t");
					if (part.length == 3) {
						UUID who = UUID.fromString(part[0]);
						BEST.put(who, Integer.parseInt(part[1]));
						NAMES.put(who, part[2]);
					}
				}
			}
		} catch (Exception ignored) {
			// A ledger that cannot be read is an empty one.
		}
	}

	private static void save(ServerLevel level) {
		try {
			Path file = ledger(level);
			Files.createDirectories(file.getParent());
			List<String> rows = new ArrayList<>();
			BEST.forEach((who, best) -> rows.add(who + "\t" + best + "\t" + NAMES.getOrDefault(who, "someone")));
			Files.write(file, rows);
		} catch (Exception ignored) {
			// The count is kept in memory until the next time it can be written.
		}
	}

	private static void readOut(ServerPlayer player, ServerLevel level) {
		load(level);
		List<Map.Entry<UUID, Integer>> rows = new ArrayList<>(BEST.entrySet());
		rows.sort(Map.Entry.<UUID, Integer>comparingByValue().reversed());
		player.sendSystemMessage(Txt.of("&7The roll, best runs first."));
		for (int i = 0; i < Math.min(5, rows.size()); i++) {
			player.sendSystemMessage(Txt.of("&f" + (i + 1) + ". &7" + NAMES.getOrDefault(rows.get(i).getKey(), "someone") + " &f" + rows.get(i).getValue()));
		}
		player.sendSystemMessage(Txt.of("&7Yours: &f" + BEST.getOrDefault(player.getUUID(), 0) + "&7. There is one more name than there should be."));
	}

	/** What the ground does to somebody who stays: the number they are looking at, and now and then a small thing nobody explains. */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		load(level);
		int[] run = RUN.computeIfAbsent(player.getUUID(), key -> new int[2]);
		Vec3 eye = player.getEyePosition();
		BlockHitResult hit = level.clip(new ClipContext(eye, eye.add(player.getLookAngle().scale(7)), ClipContext.Block.OUTLINE, ClipContext.Fluid.NONE, player));
		int next = run[0] % 9 + 1;
		if (hit.getType() == HitResult.Type.BLOCK && oreAt(level, hit.getBlockPos()) != null) {
			int n = number(hit.getBlockPos());
			Txt.actionBar(player, n == next ? "&aNo. " + n + ". It is the next one." : n == run[0] ? "&7No. " + n + ". Counted twice, one more." : "&7No. " + n + ". You want " + next + ".");
		} else if (run[1] > 1) {
			Txt.actionBar(player, "&7Run " + run[1] + ". Next is " + next + ".");
		}
		int roll = level.getRandom().nextInt(1100);
		if (roll == 0) {
			int people = 1;
			for (ServerPlayer other : level.players()) {
				if (other != player && other.distanceToSqr(player) < 900) {
					people++;
				}
			}
			final int real = people;
			Txt.actionBar(player, "&7You count the party. " + (real + 1) + ".");
			Acts.sound(player, "block.note_block.bell", 0.8, 0.7);
			Tasks.later(70, () -> Txt.actionBar(player, "&7You count again. " + real + "."));
		} else if (roll == 1) {
			shift++;
			for (ServerPlayer other : level.players()) {
				Txt.actionBar(other, "&7Every number in sight goes up by one.");
				Acts.sound(other, "block.note_block.bell", 1.0, 1.2);
			}
		} else if (roll == 2) {
			long day = Math.max(1, level.getGameTime() / 24000L - 3 - level.getRandom().nextInt(20));
			player.sendSystemMessage(Txt.of("&8Your file says you were here on day " + day + ". The entry is in your hand."));
			Acts.sound(player, "block.note_block.pling", 0.5, 0.5);
		}
	}

	// the land

	/**
	 * Four kinds of ground in cells about 240 blocks across. Tally hills are high and rolling with tally marks of four grooves and a stroke
	 * cut into the flanks. Fence flats are plain with ditches ruled across them and fence posts to the horizon. Ledger fields are ruled in
	 * squares at four heights and carry counted heaps that climb in steps of four. Roll canyons are laid in shelves of eight with round pits.
	 */
	private static final class Count extends Land {
		private static final int BASE = 80;
		private final BlockState stone = b("cc:numbered_ruled_stone"), chalk = b("cc:numbered_chalk"), board = b("cc:numbered_board"), stamp = b("cc:numbered_stamp"), bed = b("bedrock"),
			air = b("air"), tag = b("white_concrete"), string = b("red_concrete"), post = b("stripped_birch_log[axis=y]"), rail = b("birch_fence"), leaves = b("birch_leaves[persistent=true]"),
			log = b("birch_log[axis=y]"), paper = b("white_wool"), ink = b("black_concrete"), slab = b("smooth_stone"), grey = b("light_gray_concrete");

		Count(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return 40;
		}

		private record Here(int kind, int top, int flag) {
		}

		private Here here(int x, int z) {
			Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 240);
			int kind = (int) (cell.roll(1) * 4);
			double blend = Noise.step(2, 46, cell.edge());
			double own = BASE;
			int flag = 0;
			switch (kind) {
				case 0 -> {
					double t = Math.max(0, 0.5 + 0.5 * Noise.layers(seed ^ 11, x, z, 130, 3));
					own = BASE + 6 + 52 * Math.pow(t, 1.5) + 2 * Noise.at(seed ^ 12, x, z, 18);
					int u = Math.floorMod(x, 48), v = Math.floorMod(z, 64);
					if (own > BASE + 12 && v < 46) {
						boolean groove = false;
						for (int j = 0; j < 4; j++) {
							groove |= u == 4 + 8 * j || u == 5 + 8 * j;
						}
						groove |= u < 36 && Math.abs(u - (3 + v * 30.0 / 46)) < 1.2;
						if (groove) {
							own -= 3;
							flag = 1;
						}
					}
				}
				case 1 -> {
					own = BASE + Math.round(2 * Noise.at(seed ^ 13, x, z, 40));
					if (Math.floorMod(z, 96) < 3) {
						own = BASE - 6;
						flag = 2;
					}
				}
				case 2 -> {
					int gx = Math.floorDiv(x, 24), gz = Math.floorDiv(z, 24);
					own = BASE + (int) (Noise.unit(Noise.hash(seed ^ 21, gx, gz)) * 4);
					if (Math.floorMod(x, 24) == 0 || Math.floorMod(z, 24) == 0) {
						own -= 1;
						flag = 3;
					}
					Noise.Cell heap = Noise.cell(seed ^ 22, x, z, 180);
					if (heap.distance() < 58) {
						own += 4 * Math.floor((1 - heap.distance() / 58) * 14);
						flag = flag == 3 ? 3 : 4;
					}
				}
				default -> {
					double s = Math.clamp(0.5 + 0.9 * Noise.at(seed ^ 32, x, z, 160) + 0.25 * Noise.layers(seed ^ 33, x, z, 40, 2), 0, 1);
					own = BASE - 16 + 8 * Math.round(s * 12);
					Noise.Cell pit = Noise.cell(seed ^ 34, x, z, 70);
					if (pit.distance() < 8) {
						own = Math.min(own, BASE - 28);
						flag = 5;
					}
				}
			}
			return new Here(kind, (int) Math.round(Noise.mix(BASE, own, blend)), flag);
		}

		@Override
		public int surface(int x, int z) {
			return here(x, z).top;
		}

		@Override
		public int biome(int x, int z) {
			return (int) (Noise.cell(seed ^ 1, x, z, 240).roll(1) * 4);
		}

		@Override
		public void column(Column c) {
			Here h = here(c.x, c.z);
			int top = h.top;
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top, stone);
			for (int y = c.minY + 2; y < top - 3; y++) {
				if (Math.floorMod(y * 3 + c.x * 2 + c.z, 29) == 0) {
					c.set(y, chalk);
				}
			}
			if (h.kind == 0 || h.kind == 3) {
				// Tunnels where two slow fields cross zero.
				for (int y = -40; y < top - 8; y += 4) {
					double a = Noise.at(seed ^ 41, c.x, y, c.z, 38), b = Noise.at(seed ^ 42, c.x, y, c.z, 38);
					if (Math.abs(a) < 0.06 && Math.abs(b) < 0.06) {
						c.fill(y, y + 3, air);
					}
				}
			}
			switch (h.kind) {
				case 0 -> c.set(top, h.flag == 1 ? chalk : stone);
				case 1 -> {
					c.fill(top - 2, top - 1, board);
					c.set(top, h.flag == 2 ? chalk : board);
				}
				case 2 -> {
					c.fill(top - 2, top - 1, board);
					c.set(top, h.flag == 3 ? chalk : h.flag == 4 && Math.floorMod(top, 12) == 0 ? stamp : stone);
				}
				default -> {
					c.set(top, h.flag == 5 ? stamp : Math.floorMod(top, 16) == 0 ? stamp : stone);
					for (int y = BASE - 16; y < top; y += 8) {
						c.set(y, chalk);
					}
				}
			}
		}

		@Override
		public void dress(Dresser d) {
			// Tally hills: standing stones with numbers painted on them, and gates of ruled stone.
			d.scatter(0.5, 0, (x, y, z) -> {
				int len = d.range(7, 13);
				d.post(x, y, z, len, stone);
				d.post(x + 1, y, z, len - 2, stone);
				for (int i = 2; i < len - 1; i += 3) {
					d.set(x, y + i, z - 1, paper);
					d.set(x + 1, y + i, z - 1, ink);
				}
			});
			d.scatter(0.12, 0, (x, y, z) -> d.arch(x, y - 1, z, d.range(0.0, Math.PI), d.range(16.0, 26.0), d.range(10.0, 16.0), 1.6, stone));
			// Fence flats: posts to the horizon in rows, each with a tag, and a few trees with tags on them.
			for (int x = d.x0; x < d.x0 + 16; x++) {
				for (int z = d.z0; z < d.z0 + 16; z++) {
					if (biome(x, z) == 1 && Math.floorMod(x, 27) == 0 && here(x, z).flag != 2) {
						int y = d.top(x, z) + 1;
						d.set(x, y + 2, z, rail);
						if (Math.floorMod(z, 6) == 0) {
							d.post(x, y, z, 5, post);
							d.set(x + 1, y + 3, z, tag);
							d.set(x + 1, y + 2, z, string);
						}
					}
				}
			}
			d.scatter(0.25, 1, (x, y, z) -> {
				d.tree(x, y, z, d.range(5, 8), d.range(2.5, 3.5), log, leaves);
				d.set(x + 1, y + 2, z, tag);
			});
			// Ledger fields: stakes with tags, heaps of paper.
			d.scatter(1.2, 2, (x, y, z) -> {
				int len = d.range(3, 5);
				d.post(x, y, z, len, board);
				d.set(x, y + len, z, tag);
			});
			d.scatter(0.4, 2, (x, y, z) -> d.blob(x, y, z, d.range(2.0, 4.0), 1.6, d.range(2.0, 4.0), 0.4, true, paper));
			// Roll canyons: spires and bridges, and tags on string hung across the gaps.
			d.scatter(0.4, 3, (x, y, z) -> d.spike(x, y, z, d.range(2.0, 3.5), d.range(10, 22), 0.2, -0.1, stone));
			d.scatter(0.18, 3, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(18.0, 30.0), d.range(8.0, 18.0), 1.4, slab));
			d.scatter(0.5, 3, (x, y, z) -> d.blob(x, y, z, 2, 1.2, 2, 0.3, false, grey));
		}
	}

	// what is in it

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("numbered_ruled_stone", "Ruled Stone", 1.4, 0, "Grey stone with faint blue lines across it, in case anybody wants to write on it.");
		kit.block("numbered_chalk", "Notch Chalk", 0.8, 0, "White and dusty. It fills every cut that was made in the hills and does not stay in them.");
		kit.block("numbered_board", "Fence Board", 1.0, 0, "Pale timber with a number on the end. The number is in the same hand as the others.");
		kit.block("numbered_stamp", "Red Stamp", 1.2, 0, "A square of red that says what happened to this ground. It says it in the margin and smudged.");
		kit.ore("numbered_tallystone", "Tallystone", 0, -20, 150, 0, Items.FLINT, "Grey rock with bars in it, four and then one across. It is always one short of what you counted.");
		kit.ore("numbered_notchiron", "Notchiron", 1, -40, 130, 0, Items.IRON_NUGGET, "Iron with a nick in it, cut for every one that was used. It is the iron that remembers.");
		kit.ore("numbered_surplite", "Surplite", 2, -64, 50, 3, Items.AMETHYST_SHARD, "Always two where there was one. Break it and count the pieces. Do not count them twice.");
		kit.ore("numbered_ordinal_tin", "Ordinal Tin", 3, -64, 10, 0, Items.COPPER_INGOT, "Soft and pale. It comes in rings that are first, second and third and never all three at once.");
		kit.part("numbered_spare_one", "The Spare One", Items.NAME_TAG, "A tag with no number on it. It is the only one in the copy that has none, and it is warm.");

		kit.armour("numbered_tagged", "Tagged", new String[] {"Counting Cap", "Tally Board", "Tag Skirt", "Numbered Boots"}, 0xE8D8A0, 1.0,
				"Luggage tags hang over all of it like feathers and every one has a number. The breastplate is a slate board cut in fives.", HEALTH, 30, DEFENSE, 30)
			.two("Labelled. +60 Defense and +20 Health.", DEFENSE, 60, HEALTH, 20)
			.four("Tally: each kill cuts a notch up to five. Each notch is 20 more Defense for a while. On the fifth the board is full and the kill strikes through. Everything within five blocks is cut for 260 and the notches go back to nought.", STRENGTH, 40)
			.always(player -> {
				int notches = NOTCHES.getOrDefault(player.getUUID(), 0);
				if (notches > 0) {
					act.buff(player, "numbered_notches", 3.5, DEFENSE, 20 * notches);
				}
			})
			.on(1, Kit.onKill("Strike Through", 0, "With the whole set worn each kill cuts a notch. The fifth cuts everything within five blocks for 260 and clears the board.", (player, target) -> {
				if (Gear.setForm(player, "numbered_tagged") <= 0) {
					return;
				}
				int n = NOTCHES.merge(player.getUUID(), 1, Integer::sum);
				Acts.sound(player, "block.gravel.break", 0.8, 1.4);
				if (n >= 5) {
					NOTCHES.put(player.getUUID(), 0);
					Vec3 at = player.position();
					Gear.nearby(player.level(), at, 5, Gear.enemies(player)).forEach(each -> act.strike(player, each, 260));
					Sfx.circle(player.level(), at.add(0, 0.3, 0), 5, ParticleTypes.SWEEP_ATTACK, 24);
					Acts.sound(player, "block.note_block.bell", 1.2, 0.8);
				}
			})).winged().make();

		kit.gear("numbered_ruler", "Long Ruler", ItemKind.SWORD, true, "Every mark on it is correct. The two ends do not agree about which way is up.",
			List.of(Kit.click("Measure Twice", 60, 9, "Draws a line ten blocks long ahead of you. Everything on it is cut for 150 and again half a second later for 150 more.", player -> {
				Vec3 at = player.position(), look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				for (int i = 0; i < 2; i++) {
					Tasks.later(i * 10, () -> {
						Gear.nearby(player.level(), at, 10.5, Gear.enemies(player)).forEach(each -> {
							Vec3 rel = each.position().subtract(at);
							double along = rel.dot(look), side = Math.abs(rel.x * look.z - rel.z * look.x);
							if (along > 0 && along < 10 && side < 1.6) {
								act.strike(player, each, 150);
							}
						});
						for (int s = 1; s <= 10; s++) {
							Sfx.burst(player.level(), at.add(look.scale(s)).add(0, 0.6, 0), ParticleTypes.CLOUD, 1, 0.05);
						}
						Acts.sound(player, "item.axe.strip", 1.0, 1.4);
					});
				}
			})), DAMAGE, 205, STRENGTH, 80, CRIT_DAMAGE, 45, SPEED, 8);
		kit.gear("numbered_stamp_maul", "Rubber Stamp", ItemKind.AXE, false, "It comes down square and leaves the ground with a date on it.",
			List.of(Kit.click("Approved", 55, 10, "Brings the stamp down on the spot you look at, up to twelve blocks away. Everything within three and a half blocks is cut for 240 and held nearly still for a second and a half.", player -> {
				Vec3 at = Acts.aim(player, 12);
				act.blast(player, at, 0xC8503C, 3.5, 12, 240, hit -> hit.forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Acts.effect(each, MobEffects.SLOWNESS, 1.5, 6);
					}
				}));
				Acts.sound(player, "block.anvil.land", 0.8, 1.3);
			})), DAMAGE, 215, STRENGTH, 95, DEFENSE, 15);
		kit.gear("numbered_ticket_punch", "Ticket Punch", ItemKind.DAGGER, false, "It takes a small round piece out of whatever it is shown. The pieces are not in the tray.",
			List.of(Kit.onHit("Clip", 0, "Hitting the same enemy again within five seconds clips it for 90 more.", (player, target) -> {
				long now = player.level().getGameTime();
				UUID last = CLIPPED.get(player.getUUID());
				if (target.getUUID().equals(last) && now - CLIPPED_AT.getOrDefault(player.getUUID(), 0L) <= 100) {
					act.strike(player, target, 90);
					Acts.sound(player, "block.chain.hit", 1.0, 1.6);
				}
				CLIPPED.put(player.getUUID(), target.getUUID());
				CLIPPED_AT.put(player.getUUID(), now);
			})), DAMAGE, 150, STRENGTH, 70, CRIT_CHANCE, 20, CRIT_DAMAGE, 60, SPEED, 12);
		kit.gear("numbered_abacus", "Abacus", ItemKind.STAFF, false, "The beads were all pushed to one side to show that nothing was owed. Then somebody pushed one back.",
			List.of(Kit.click("Carry the One", 70, 12, "Five beads slide across a row eight blocks ahead, left to right. Each goes off a few ticks after the last for 170.", player -> {
				Vec3 look = com.civilcraft.slayer.Kit.flat(player.getLookAngle()), right = new Vec3(-look.z, 0, look.x), mid = player.position().add(look.scale(8));
				for (int i = 0; i < 5; i++) {
					Vec3 at = mid.add(right.scale((i - 2) * 2.6));
					act.blast(player, at, 0xE0C890, 1.9, 8 + i * 6, 170, hit -> {
					});
				}
				Acts.sound(player, "block.note_block.hat", 1.2, 1.2);
			})), DAMAGE, 84, INTELLIGENCE, 224);
		kit.gear("numbered_pointer", "Pointer", ItemKind.SPEAR, false, "A teacher's stick with a small hand at the end. The hand points at whoever is not paying attention.",
			List.of(Kit.click("Name Called", 45, 8, "Picks the enemy you are looking at up to twenty blocks away and cuts it for 210. It is pulled to two blocks in front of you.", player -> {
				Vec3 eye = player.getEyePosition(), look = player.getLookAngle();
				LivingEntity pick = Gear.nearby(player.level(), player.position(), 20, Gear.enemies(player)).stream()
					.filter(each -> each.position().add(0, each.getBbHeight() / 2, 0).subtract(eye).normalize().dot(look) > 0.96)
					.min(Comparator.comparingDouble(each -> each.distanceToSqr(player))).orElse(null);
				if (pick == null) {
					return;
				}
				act.strike(player, pick, 210);
				if (!Gear.resistsControl(pick)) {
					Vec3 to = player.position().add(com.civilcraft.slayer.Kit.flat(look).scale(2));
					pick.teleportTo(to.x, to.y, to.z);
					pick.needsSync = true;
				}
				Acts.sound(player, "block.note_block.bell", 1.0, 1.5);
			})), DAMAGE, 178, STRENGTH, 85, SPEED, 10);

		kit.tool(ItemKind.PICKAXE, "numbered_notch_pick", "Notch Pick", "It takes a bite out of the rock the same size every time.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "numbered_marking_axe", "Marking Axe", "It blazes the tree and then fells it. The blaze is a number.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "numbered_post_spade", "Post Spade", "Square and narrow. It digs a hole for a post and no other shape.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "numbered_row_hoe", "Row Hoe", "It rules a furrow in the ground. They are all exactly this far apart.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "numbered_line_rod", "Line Rod", "Marked in feet along the line. The marks go on past the end of it.", null, INTELLIGENCE, 20);

		kit.charm("numbered_spare_tag", "Spare Tag", Items.NAME_TAG, "Tied to your wrist by whoever counted you. There is a number on it and it is not yours.",
			"While another player stands within five blocks of you, you have 80 more Defense.", player -> {
				for (ServerPlayer other : player.level().players()) {
					if (other != player && other.distanceToSqr(player) < 25) {
						act.buff(player, "numbered_spare_tag", 1, DEFENSE, 80);
						return;
					}
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("numbered_loose_tally", "Loose Tally", Items.STICK, "Five bars and a stroke across. The stroke is a different pencil.",
			"Every five seconds you mend 1% of your health for each enemy within eight blocks, to five.", player -> {
				if (Acts.every(player, "numbered_loose_tally", 5)) {
					int n = Gear.nearby(player.level(), player.position(), 8, Gear.enemies(player)).size();
					if (n > 0) {
						Acts.heal(player, 0.01 * Math.min(5, n));
					}
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("numbered_counted_biscuit", "Counted Biscuit", Items.COOKIE, "There are twelve in the tin. There were twelve in the tin before you opened it.", "Eat", "Heals 30% of your health and gives 70 more Strength for 20 seconds.", 25, player -> {
			Acts.heal(player, 0.3);
			act.buff(player, "numbered_counted_biscuit", 20, STRENGTH, 70);
		}, "minecraft:wheat", 1, "minecraft:sugar", 1);
		kit.food("numbered_thirteenth_bun", "Thirteenth Bun", Items.PUMPKIN_PIE, "A baker's dozen. Count the bakery's twelve and then the one on the plate.", "Eat", "Heals 20% of your health and gives 50 more Defense and 15 more Speed for 30 seconds.", 40, player -> {
			Acts.heal(player, 0.2);
			act.buff(player, "numbered_thirteenth_bun", 30, DEFENSE, 50, SPEED, 15);
		}, "minecraft:wheat", 1, "minecraft:egg", 1);
		kit.odd("numbered_hand_counter", "Hand Tally Counter", Items.CLOCK, "A steel case with four wheels and a thumb button. It reads one more than you pressed it.",
			Kit.click("Press", 40, 20, "Cuts everything within eight blocks for 70 for every block you have mined in order, to nine. Then your run goes back to nought and the ledger of best runs is read out.", player -> {
				ServerLevel level = player.level();
				int[] run = RUN.computeIfAbsent(player.getUUID(), key -> new int[2]);
				int n = Math.min(9, run[1]);
				if (n > 0) {
					Gear.nearby(level, player.position(), 8, Gear.enemies(player)).forEach(each -> act.strike(player, each, 70.0 * n));
					Sfx.circle(level, player.position().add(0, 0.3, 0), 8, ParticleTypes.CLOUD, 40);
				}
				finish(player, level, run[1]);
				run[0] = 0;
				run[1] = 0;
				Acts.sound(player, "block.note_block.pling", 1.0, 1.8);
				readOut(player, level);
			}));

		creatures(kit);
		site("numbered_roll_hall", "The Roll Hall", 4, "numbered_tagged", "numbered_tagged", "numbered_spare");
		site("numbered_stone_yard", "The Stone Yard", 3, "numbered_spare", "numbered_spare", "numbered_tagged");
		site("numbered_gatehouse", "The Gatehouse", 3, "numbered_tagged", "numbered_spare", "numbered_one_more");
		site("numbered_ball_cage", "The Ball Cage", 3, "numbered_spare", "numbered_tagged", "numbered_one_more");
		// Subject site, thin point and post: numbered_the_count, numbered_counter_hole, numbered_post.
		kit.loot("numbered_roll_hall", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("numbered_counted_biscuit", 1, 3, 0.6), Loot.rare("numbered_spare_tag", 0.02));
		kit.loot("numbered_stone_yard", Loot.drop("minecraft:flint", 3, 9, 0.7), Loot.drop("numbered_thirteenth_bun", 1, 2, 0.5), Loot.rare("numbered_loose_tally", 0.02));
		kit.loot("numbered_gatehouse", Loot.drop("minecraft:iron_nugget", 4, 12, 0.7), Loot.drop("numbered_counted_biscuit", 1, 2, 0.5), Loot.rare("numbered_hand_counter", 0.01));
		kit.loot("numbered_ball_cage", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("numbered_thirteenth_bun", 1, 3, 0.6), Loot.rare("numbered_loose_tally", 0.02));
		kit.loot("numbered_roll_room", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("numbered_thirteenth_bun", 2, 4, 0.8));
		kit.loot("numbered_the_count", Loot.drop("numbered_hand_counter", 1, 1, 1.0), Loot.drop("numbered_counted_biscuit", 2, 4, 0.8));
		kit.loot("numbered_counter_hole", Loot.drop("minecraft:flint", 3, 8, 0.7));
		kit.loot("numbered_post", Loot.drop("numbered_counted_biscuit", 2, 4, 0.8), Loot.drop("numbered_thirteenth_bun", 1, 3, 0.7));

		if (!listening) {
			listening = true;
			PlayerBlockBreakEvents.AFTER.register((world, player, pos, state, entity) -> {
				if (player instanceof ServerPlayer digger && world instanceof ServerLevel level && Copies.of(level) instanceof Numbered here) {
					Ore ore = here.oreAt(level, pos);
					if (ore == null) {
						// The block is already gone, so the registry cannot say which it was: ask the state that was broken.
						String path = BuiltInRegistries.BLOCK.getKey(state.getBlock()).getPath();
						for (Ore each : here.ores()) {
							if (each.blockId().equals(path)) {
								ore = each;
							}
						}
					}
					if (ore != null) {
						counted(digger, level, pos, ore);
					}
				}
			});
		}
	}

	private void creatures(Kit kit) {
		tagged = kit.creature(MobType.define("numbered_tagged", EntityTypes.ZOMBIE).name("Tagged").hp(22).speed(0.95).every(60, mob -> {
			// It marks the spot you stand on and then marks it again a second later. Count anything twice and it goes off twice.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 144 && mob.level() instanceof ServerLevel level) {
				Vec3 at = player.position();
				Telegraph.circle(level, at, 2.6, 28, BUFF).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 2.6) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.05).knockback(0));
					}
					Telegraph.circle(level, at, 2.6, 22, RED).onFire(() -> {
						if (player.isAlive() && player.position().distanceTo(at) <= 2.6) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0));
						}
					});
				});
				Acts.sound(mob, "block.note_block.hat", 1.0, 1.0);
			}
		}), Look.suit("numbered_tagged").withHead());
		spare = kit.creature(MobType.define("numbered_spare", EntityTypes.SKELETON).name("Spare").hp(24).equip(EquipmentSlot.MAINHAND, "minecraft:bow").every(70, mob -> {
			// It shoots where you stand, and at the same moment at the same place on the other side of it. There is one more of you over there.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 196 && player.distanceToSqr(mob) > 16 && mob.level() instanceof ServerLevel level) {
				Vec3 at = player.position(), across = mob.position().add(mob.position().subtract(at));
				for (Vec3 spot : List.of(at, across)) {
					Telegraph.circle(level, spot, 2.2, 30, SLATE).onFire(() -> {
						if (player.isAlive() && player.position().distanceTo(spot) <= 2.2) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0));
						}
					});
				}
				Acts.sound(mob, "block.note_block.bell", 1.0, 0.7);
			}
		}), Look.suit("numbered_spare").withHead());
		oneMore = kit.creature(MobType.define("numbered_one_more", EntityTypes.ZOMBIE).name("One More").hp(20).speed(1.0).every(80, mob -> {
			// It stands closer than anybody does and goes off where it stands.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 25 && mob.level() instanceof ServerLevel level) {
				Vec3 at = mob.position();
				Telegraph.circle(level, at, 3, 26, CHALK).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 3) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0));
					}
				});
				Acts.sound(mob, "block.note_block.pling", 0.8, 0.6);
			}
		}), Look.suit("numbered_one_more").withHead());
		MobType census = kit.creature(MobType.define("numbered_census", EntityTypes.VINDICATOR).name("Census Taker").hp(46).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:iron_axe").every(60, mob -> {
				// It counts the room. Everybody near its target is ringed, and there is one ring more than there are people.
				if (mob.getTarget() instanceof ServerPlayer first && first.distanceToSqr(mob) < 196 && mob.level() instanceof ServerLevel level) {
					List<Vec3> spots = new ArrayList<>();
					for (ServerPlayer each : level.players()) {
						if (each.distanceToSqr(first) < 144) {
							spots.add(each.position());
						}
					}
					spots.add(first.position().add(mob.getRandom().nextGaussian() * 4, 0, mob.getRandom().nextGaussian() * 4));
					for (Vec3 spot : spots) {
						Telegraph.circle(level, spot, 2.4, 36, BUFF).onFire(() -> {
							for (ServerPlayer each : level.players()) {
								if (each.isAlive() && each.position().distanceTo(spot) <= 2.4) {
									Damage.deal(each, mob, Hit.mob(Vitals.maxHp(each) * 0.08).knockback(0));
								}
							}
						});
					}
					Acts.sound(mob, "block.note_block.bell", 1.2, 0.9);
				}
			}), Look.suit("numbered_census").withHead());
		local(tagged, 6);
		local(spare, 4);
		hunter(census);
		body = kit.creature(CopyBoss.body("numbered_not_on_the_list", "Not on the List", EntityTypes.ZOMBIE, 2.4), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new NotOnTheList(this, level, centre, participants);
	}

	/**
	 * Not on the List: the one more. It is built like a person, a little too pale, with a third arm on its back and nothing on its face. It marks
	 * each of you and the same spot across the room, calls the roll in order, strikes a five bar gate through the floor and, once it is
	 * hurt, brings one more of everybody to stand in the fight.
	 */
	private static final class NotOnTheList extends CopyBoss {
		NotOnTheList(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("numbered_spare_tag", 0.06), rare("numbered_hand_counter", 0.05));
			basicAttack(pct(9), 1.7);
			move(recount(), 1.6, 11);
			move(roll(), 1.5, 14);
			move(gate(), 1.6, 12);
			move(circles("Notch", SLATE, 3.0, 12, Blk.of("minecraft:white_concrete"), target -> {
				List<Vec3> spots = round(target.position(), 4, 4.5, boss().getRandom().nextDouble() * 6);
				spots.add(target.position());
				return spots;
			}), 1.4, 9);
			move(lanes("Strike Through", RED, 2.0, 14, target -> {
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(boss().position()));
				return List.of(boss().position(), boss().position().add(way.scale(28)));
			}), 1.4, 8);
			move(carry().fromPhase(2), 2.0, 22);
			phase(0.6, () -> {
				say("&7The count is one more than it was.");
				call(oneMore, Math.max(2, present().size() + 1), 9);
			});
			phase(0.3, () -> {
				say("&7You count the room twice and come out with different numbers.");
				call(spare, 2, 9);
			});
		}

		/** Every person is struck where they stand and again at the same place across the boss, one more of them. */
		private Move recount() {
			return Move.of("Recount", (fight, target, windup) -> {
				Vec3 centre = boss().position();
				for (Vec3 at : everyone()) {
					Vec3 across = centre.add(centre.subtract(at));
					for (Vec3 spot : List.of(at, across)) {
						Telegraph mark = Telegraph.circle(level(), spot, 3.2, windup, BUFF);
						fight.mark(mark, () -> {
							fight.hit(mark, pct(15), 0.6, spot);
							Acts.sound(boss(), "block.note_block.bell", 2, 0.8);
						});
					}
				}
			});
		}

		/** The roll is called in order: a ring round the boss goes off one place at a time, and there is a ninth place that was not on the sheet. */
		private Move roll() {
			return Move.of("Roll Call", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double turn = boss().getRandom().nextDouble() * 6;
				for (int i = 0; i < 9; i++) {
					Vec3 spot = i < 8 ? at.add(Math.cos(turn + i * Math.PI / 4) * 9, 0, Math.sin(turn + i * Math.PI / 4) * 9) : at;
					Telegraph mark = Telegraph.circle(level(), spot, 3.4, windup + i * 9, i < 8 ? SLATE : RED);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(12), 0.5, spot);
						Acts.sound(boss(), "block.note_block.pling", 1.5, 0.6 + 0.1 * Math.min(8, (int) spot.distanceTo(at) / 2));
					});
				}
			});
		}

		/** Four bars and a stroke across them, struck one after another toward whoever it is looking at. */
		private Move gate() {
			return Move.of("Five Bar Gate", (fight, target, windup) -> {
				Vec3 from = boss().position(), way = com.civilcraft.slayer.Kit.flat(target.position().subtract(from)), side = new Vec3(-way.z, 0, way.x);
				for (int i = 0; i < 5; i++) {
					Vec3 a = i < 4 ? from.add(way.scale(4)).add(side.scale((i - 1.5) * 5)) : from.add(way.scale(4)).add(side.scale(-8));
					Vec3 b = i < 4 ? a.add(way.scale(20)) : from.add(way.scale(24)).add(side.scale(8));
					Telegraph mark = Telegraph.line(level(), a, b, 2.0, windup + i * 12, i < 4 ? BUFF : RED);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(13), 0.6, a.add(b).scale(0.5));
						Acts.sound(boss(), "block.gravel.break", 2, 0.7);
					});
				}
			});
		}

		/** Carry the one: a ring goes out from the boss and then a wider one, and what is left standing between them is cut. */
		private Move carry() {
			return Move.of("Carry the One", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double[][] bands = {{3, 8}, {11, 17}};
				for (int i = 0; i < bands.length; i++) {
					Telegraph mark = Telegraph.ring(level(), at, bands[i][0], bands[i][1], windup + i * 16, SLATE);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(20), 0.8, at);
						Acts.sound(boss(), "block.bell.resonate", 2, 0.6);
					});
				}
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState skin = Blk.of("white_concrete"), grey = Blk.of("light_gray_concrete"), slate = Blk.of("cc:numbered_ruled_stone"), tag = Blk.of("cc:numbered_board"),
				string = Blk.of("red_concrete"), dark = Blk.of("black_concrete");
			Body figure = Body.on(boss())
				.block(grey, -0.7, 1.6, 0, 1.2f, 3.2f, 1.2f).block(grey, 0.7, 1.6, 0, 1.2f, 3.2f, 1.2f)
				.block(skin, 0, 4.8, 0, 3.0f, 3.4f, 1.6f).block(slate, 0, 5.0, 0.85, 2.4f, 2.4f, 0.2f)
				.block(dark, -0.7, 5.8, 0.98, 0.2f, 1.2f, 0.1f).block(dark, 0.0, 5.8, 0.98, 0.2f, 1.2f, 0.1f).block(dark, 0.7, 5.8, 0.98, 0.2f, 1.2f, 0.1f)
				.block(skin, -2.0, 4.8, 0, 1.0f, 3.4f, 1.0f).block(skin, 2.0, 4.8, 0, 1.0f, 3.4f, 1.0f).block(skin, 0.2, 5.4, -1.3, 0.9f, 3.2f, 0.9f)
				.block(skin, 0.15, 7.6, 0, 2.0f, 2.2f, 2.0f).block(grey, 0.15, 7.7, 1.02, 1.2f, 0.12f, 0.1f)
				.block(tag, -2.0, 3.0, 0.6, 0.8f, 1.1f, 0.15f).block(string, -2.0, 3.7, 0.6, 0.08f, 0.8f, 0.08f)
				.block(tag, 2.0, 3.2, -0.6, 0.8f, 1.1f, 0.15f).block(string, 2.0, 3.9, -0.6, 0.08f, 0.8f, 0.08f);
			figure.start();
			onCleanup(figure::stop);
		}
	}
}
