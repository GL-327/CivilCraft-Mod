package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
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
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import com.civilcraft.world.copies.Kit;
import com.civilcraft.world.copies.Letter;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.copies.piece.SetPiece;
import com.civilcraft.world.copies.piece.StoneCircle;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy A11, The Longest Day. Subject: one postcard of standing stones at sunrise. Short turf on rolling chalk, barrows on every ridge, a
 * circle of stones 320 across with an avenue a mile and a half long and a sun that sits low in the east and never sets, so it never
 * rises either. Every shadow is long and lies to the west. The land ends in the white edge of the card. The one thing only this copy
 * does is let a shadow open a barrow: when the long shadow comes round to face one, its door stone goes.
 */
public final class LongestDay extends Copy {
	private static final String[] PARTS = {"chalk_downs", "barrow_ridge", "dewpond_combe", "gorse_heath"};
	private static final int DEW = 0x6F93B8;
	private static final int GOLD = 0xE8B84A;
	private static final int DUSK = 0x3C4A66;
	/** How long the shadow takes to go once round the sky, in ticks. */
	private static final long SHADOW_ROUND = 48_000;
	/** How far to either side of the shadow's line a barrow still opens, in radians. It is over each one for about three minutes. */
	private static final double SHADOW_WIDTH = 0.22;
	/** Where a bearing points, from east round by the south. */
	private static final String[] WAYS = {"east", "south east", "south", "south west", "west", "north west", "north", "north east"};
	/** The circle's middle and the height of its ground, from the land that was made last. */
	private static final int[] CIRCLE = new int[3];
	private static final Map<UUID, Integer> KNAPS = new HashMap<>();
	private static Acts acts;
	private static MobType sitter;
	private static MobType shade;
	private static MobType body;

	public LongestDay() {
		super(Letter.A, 11, "The Longest Day", 0xE8B84A);
	}

	@Override
	public String subject() {
		return "one postcard of standing stones at sunrise, pinned to a board in the first copy and postmarked, message illegible";
	}

	@Override
	public String arrival() {
		return "Reading: warm. The sun is up and has been for some time.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:longestday_chalk", "cc:longestday_turf", "cc:longestday_sarsen");
	}

	@Override
	public String bossPlace() {
		return "longestday_sunless_ring";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Downs(seed);
	}

	/**
	 * Now and then something small goes wrong. A gull crosses with the wavy black lines of a postmark behind it. The sun dips a hand's
	 * breadth and every bird goes quiet, then it comes back. Near the altar stone somebody has written in the dew. And once a second a
	 * barrow door near somebody is looked at: if the long shadow is lying toward it, the door stone goes.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		Vec3 here = player.position();
		int roll = level.getRandom().nextInt(700);
		if (roll < 2) {
			Vec3 from = here.add(-30, 14, level.getRandom().nextInt(40) - 20);
			for (int i = 0; i < 30; i++) {
				int step = i;
				Tasks.later(i * 2, () -> {
					Vec3 at = from.add(step * 2.0, Math.sin(step * 0.8) * 0.9, 0);
					Sfx.burst(level, at, ParticleTypes.SMOKE, 1, 0);
				});
			}
			Acts.sound(level, here.add(-8, 12, 0), "entity.phantom.swoop", 0.8, 1.6);
		} else if (roll < 3) {
			Acts.effect(player, MobEffects.DARKNESS, 3, 0);
			Acts.sound(player, "ambient.cave", 0.6, 0.6);
		}
		if (CIRCLE[2] != 0 && Math.hypot(here.x - (CIRCLE[0] - 30), here.z - CIRCLE[1]) < 9 && level.getRandom().nextInt(80) == 0) {
			Txt.actionBar(player, "&7Somebody has written in the dew on the stone: wish you were here");
		}
		if (CIRCLE[2] != 0 && Math.hypot(here.x - CIRCLE[0], here.z - CIRCLE[1]) < 60 && level.getRandom().nextInt(8) == 0) {
			Txt.actionBar(player, "&eThe long shadow lies to the " + way(shadow(level)) + ". &7Barrows on that side are open");
		}
		barrows(player, level);
	}

	/** Where the long shadow points now, as an angle from east round by the south. */
	private static double shadow(ServerLevel level) {
		return (level.getGameTime() % SHADOW_ROUND) / (double) SHADOW_ROUND * Math.PI * 2;
	}

	static String way(double angle) {
		return WAYS[Math.floorMod((int) Math.round(angle / (Math.PI / 4)), WAYS.length)];
	}

	/** Looks for door stones within a few blocks and takes away any that the long shadow is lying toward. */
	private static void barrows(ServerPlayer player, ServerLevel level) {
		if (CIRCLE[2] == 0) {
			return;
		}
		double shadow = shadow(level);
		BlockPos at = player.blockPosition();
		BlockPos.MutableBlockPos spot = new BlockPos.MutableBlockPos();
		boolean near = false;
		for (int dx = -5; dx <= 5; dx++) {
			for (int dy = -3; dy <= 4; dy++) {
				for (int dz = -5; dz <= 5; dz++) {
					spot.set(at.getX() + dx, at.getY() + dy, at.getZ() + dz);
					if (!level.getBlockState(spot).is(Blocks.CHISELED_STONE_BRICKS)) {
						continue;
					}
					near = true;
					double bearing = Math.atan2(spot.getZ() - CIRCLE[1], spot.getX() - CIRCLE[0]);
					double off = Math.abs(Math.atan2(Math.sin(bearing - shadow), Math.cos(bearing - shadow)));
					if (off < SHADOW_WIDTH) {
						Sfx.burst(level, Vec3.atCenterOf(spot), ParticleTypes.CLOUD, 6, 0.15);
						level.destroyBlock(spot.immutable(), false);
						Acts.sound(level, Vec3.atCenterOf(spot), "block.stone.break", 1.2, 0.6);
					}
				}
			}
		}
		if (near && level.getRandom().nextInt(6) == 0) {
			Txt.actionBar(player, "&7The door stone is cold. It is waiting for a shadow.");
		}
	}

	/**
	 * Four kinds of ground in cells about 300 blocks across. Chalk downs roll and have short turf with flowers in it. Barrow ridges are
	 * higher and carry the barrows. Combes are low with dew ponds in the bottoms and hawthorn on the sides. Heath is hummocky and
	 * yellow with gorse. The ground is level for 330 blocks round the circle and the avenue and comes back to the land's own by 760.
	 * Past 5,200 blocks from the middle of the world it stops at a wall of white card.
	 */
	private static final class Downs extends Land {
		private static final int BASE = 100;
		private static final int SEA = 86;
		private static final int EDGE = 5200;
		private static final int WALL = 250;
		private final BlockState bed = b("bedrock"), chalk = b("cc:longestday_chalk"), turf = b("cc:longestday_turf"), sarsen = b("cc:longestday_sarsen"),
			card = b("cc:longestday_card"), water = b("water"), flint = b("polished_blackstone"), air = b("air"), harebell = b("cornflower"), thyme = b("allium"),
			grass = b("short_grass"), log = b("oak_log[axis=y]"), leaves = b("oak_leaves[persistent=true]"), gorse = b("flowering_azalea_leaves[persistent=true]"),
			broom = b("dandelion"), lichen = b("sandstone"), moss = b("moss_block");
		private final SetPiece circle;

		Downs(long seed) {
			super(seed);
			circle = StoneCircle.circle(seed, BASE, new StoneCircle.Palette(sarsen, chalk, turf));
			CIRCLE[0] = circle.x;
			CIRCLE[1] = circle.z;
			CIRCLE[2] = BASE;
		}

		@Override
		public int seaLevel() {
			return SEA + 1;
		}

		@Override
		public List<SetPiece> pieces() {
			return List.of(circle);
		}

		private int kind(int x, int z) {
			return (int) (Noise.cell(seed ^ 1, x, z, 300).roll(1) * 4);
		}

		private boolean beyond(int x, int z) {
			return Math.hypot(x, z) > EDGE + 70 * Noise.at(seed ^ 11, x, z, 90);
		}

		/** The land's own height before the circle is set on it. */
		private int own(int x, int z) {
			if (beyond(x, z)) {
				return WALL;
			}
			Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 300);
			int kind = (int) (cell.roll(1) * 4);
			double blend = Noise.step(2, 50, cell.edge());
			double plain = BASE + 18 * Noise.layers(seed ^ 7, x, z, 240, 3) + 38 * Noise.step(0.45, 0.55, 0.5 + 0.5 * Noise.at(seed ^ 9, x, z, 520));
			double delta = switch (kind) {
				case 1 -> 12 + 10 * Noise.ridge(seed ^ 8, x, z, 160);
				case 2 -> -14;
				case 3 -> 5 * Noise.at(seed ^ 10, x, z, 24);
				default -> 0;
			};
			double h = plain + delta * blend;
			double along = Math.clamp(x - circle.x, 0, StoneCircle.AVENUE_START + StoneCircle.AVENUE + 60), away = Math.hypot(x - circle.x - along, z - circle.z);
			return (int) Math.round(Noise.mix(BASE, h, Noise.step(330, 760, away)));
		}

		@Override
		public int surface(int x, int z) {
			return circle.surface(x, z, own(x, z));
		}

		@Override
		public int biome(int x, int z) {
			return kind(x, z);
		}

		@Override
		public void column(Column c) {
			int top = own(c.x, c.z);
			c.set(c.minY, bed);
			if (top >= WALL) {
				c.fill(c.minY + 1, top, card);
				return;
			}
			c.fill(c.minY + 1, top - 1, chalk);
			// Bands of flint in the chalk.
			for (int y = c.minY + 12; y < top - 4; y += 12) {
				if (Noise.at(seed ^ 13, c.x, y, c.z, 6) > 0.2) {
					c.set(y, flint);
				}
			}
			if (top < SEA) {
				c.set(top, chalk);
				c.fill(top + 1, SEA, water);
			} else {
				c.set(top, turf);
			}
		}

		@Override
		public void dress(Dresser d) {
			// Chalk downs: harebells and thyme in the short turf, and a few sarsen markers.
			d.scatter(1.6, 0, (x, y, z) -> d.patch(x, y, z, 6, 14, harebell));
			d.scatter(1.6, 0, (x, y, z) -> d.patch(x, y, z, 6, 12, thyme));
			d.scatter(2.5, 0, (x, y, z) -> d.patch(x, y, z, 7, 18, grass));
			d.scatter(0.05, 0, (x, y, z) -> {
				int height = d.range(5, 10);
				d.post(x, y, z, height, sarsen);
				d.set(x, y + height - 2, z, lichen);
			});
			// Barrow ridges: round mounds like upturned bowls with a ring of kerb stones.
			d.scatter(0.1, 1, (x, y, z) -> {
				double r = d.range(8.0, 13.0);
				d.blob(x, y - 3, z, r, d.range(6.0, 9.0), r, 0.1, false, turf);
				for (int i = 0; i < 8; i++) {
					double a = Math.PI / 4 * i;
					d.post((int) Math.round(x + Math.cos(a) * (r + 1)), y, (int) Math.round(z + Math.sin(a) * (r + 1)), 2, sarsen);
				}
			});
			d.scatter(1.0, 1, (x, y, z) -> d.patch(x, y, z, 6, 10, harebell));
			// Combes: hawthorn on the sides and reeds of grass.
			d.scatter(0.3, 2, (x, y, z) -> d.tree(x, y, z, d.range(3, 5), d.range(2.5, 3.8), log, leaves));
			d.scatter(1.5, 2, (x, y, z) -> d.patch(x, y, z, 5, 12, grass));
			// Heath: gorse in yellow humps and broom on the ground between.
			d.scatter(1.1, 3, (x, y, z) -> d.blob(x, y, z, d.range(1.5, 2.8), d.range(1.0, 1.6), d.range(1.5, 2.8), 0.3, true, gorse));
			d.scatter(1.2, 3, (x, y, z) -> d.patch(x, y, z, 5, 12, broom));
			d.scatter(0.2, 3, (x, y, z) -> d.blob(x, y, z, d.range(1.6, 2.4), 1.0, d.range(1.6, 2.4), 0.3, false, moss));
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("longestday_chalk", "Chalk", 1.0, 0, "Soft, white and full of the shells of things that were very small. It marks your sleeves.");
		kit.block("longestday_turf", "Downs Turf", 0.6, 0, "Cropped short by something that has not been seen. It is full of thyme.");
		kit.block("longestday_sarsen", "Sarsen", 2.2, 0, "Grey stone that came a long way to lie on a hill. The lichen is on the side the sun does not leave.");
		kit.block("longestday_card", "Card Stock", 1.4, 0, "Stiff white board with blue lines ruled across it. The edge is cut, not torn.");
		kit.ore("longestday_sarsenite", "Sarsenite", 0, 0, 160, 0, Items.FLINT, "A grey vein in the chalk. It is the stone of the stones, before anybody stood it up.");
		kit.ore("longestday_meadowsilver", "Meadowsilver", 1, -30, 140, 0, Items.AMETHYST_SHARD, "Bright flakes in the turf roots. They are the colour of the underside of a leaf.");
		kit.ore("longestday_lintel_iron", "Lintel Iron", 2, -64, 70, 1, Items.RAW_IRON, "Heavy, straight and made to lie across two other things. It does not bend and it does not like to be asked.");
		kit.ore("longestday_solstice_gold", "Solstice Gold", 3, -64, 30, 3, Items.RAW_GOLD, "It holds the light of the longest day and gives it back slowly. In a dark room it is warm to look at.");
		kit.part("longestday_gnomon", "Gnomon Tip", Items.GOLD_NUGGET, "The point of the pin a shadow is cast from. It was never meant to leave the dial.");

		kit.armour("longestday_midsummer", "Midsummer Plate", new String[] {"Trilithon Helm", "Garland Plate", "Mortise Greaves", "Lichen Boots"}, 0x8E8E86, 1.0,
				"Plates of grey sarsen with lichen on them, mortised at the joints. The helm is a small trilithon with the face looking out through the arch. A garland lies across the shoulders and has not wilted.", HEALTH, 40, DEFENSE, 20)
			.two("Weighted. +40 Defense and +20 Health.", DEFENSE, 40, HEALTH, 20)
			.four("Trilithon: when you are hit and have not been for twelve seconds two stones stand up on either side of you. Everything within five blocks is thrown back and cut for 170 and you have 120 more Defense for four seconds. While you can see the sky you also mend 1.5% of your health every five seconds.", STRENGTH, 40)
			.always(player -> {
				if (player.level().canSeeSky(player.blockPosition()) && Acts.every(player, "longestday_midsummer_sun", 5)) {
					Acts.heal(player, 0.015);
				}
			})
			.on(1, Kit.onHurt("Trilithon", 12, "With the whole set worn, a hit after twelve quiet seconds stands two stones up beside you. Everything within five blocks is thrown back and cut for 170 and you have 120 more Defense for four seconds.", (player, attacker) -> {
				if (Gear.setForm(player, "longestday_midsummer") <= 0) {
					return;
				}
				Vec3 at = player.position();
				Gear.nearby(player.level(), at, 5, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 170);
					if (!Gear.resistsControl(each)) {
						Vec3 away = each.position().subtract(at).normalize();
						each.setDeltaMovement(away.x * 1.1, 0.3, away.z * 1.1);
						each.needsSync = true;
					}
				});
				act.buff(player, "longestday_trilithon", 4, DEFENSE, 120);
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 5, ParticleTypes.END_ROD, 40);
				Acts.sound(player, "block.stone.place", 1.4, 0.5);
			})).make();

		kit.gear("longestday_gnomon_blade", "Gnomon Blade", ItemKind.SWORD, true, "A blade that is also the pin of a sundial. It will tell you the time if you hold it still, and it is always the same time.",
			List.of(Kit.click("Shadow Line", 60, 9, "A line of shadow runs eighteen blocks ahead of you and three blocks wide. Everything on it is cut for 235 and slowed for three seconds.", player -> {
				act.lance(player, 0x2E3A4C, 18, 3, 235).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 50, 60);
					}
				});
				Acts.sound(player, "item.trident.throw", 1.2, 0.6);
			})), DAMAGE, 205, STRENGTH, 80, CRIT_DAMAGE, 45, SPEED, 8);
		kit.gear("longestday_flint_knife", "Flint Knife", ItemKind.DAGGER, false, "Struck from a nodule in the chalk with four blows. It cuts better than it has any right to.",
			List.of(Kit.onHit("Knap", 0, "Every third hit flakes the stone. Everything within three blocks of the target is cut for 170 and you have 25 more Speed for four seconds.", (player, target) -> {
				int n = KNAPS.merge(player.getUUID(), 1, Integer::sum);
				if (n >= 3) {
					KNAPS.put(player.getUUID(), 0);
					Gear.nearby(player.level(), target.position(), 3, Gear.enemies(player)).forEach(each -> act.strike(player, each, 170));
					act.buff(player, "longestday_knap", 4, SPEED, 25);
					Acts.sound(player, "block.stone.break", 1.0, 1.6);
				}
			})), DAMAGE, 150, STRENGTH, 70, CRIT_CHANCE, 20, CRIT_DAMAGE, 60, SPEED, 12);
		kit.gear("longestday_avenue_pole", "Avenue Pole", ItemKind.SPEAR, false, "A ranging pole with a red and white band. It is for sighting down a long straight line to a thing that is not there yet.",
			List.of(Kit.click("Line Up", 55, 8, "You run ten blocks the way you are looking and everything you pass is cut for 215. A ring goes off where you stop for 180 across four blocks.", player -> {
				Vec3 from = player.position();
				if (!Acts.blink(player, 10)) {
					return;
				}
				Gear.along(player, from, player.position(), 2.5).forEach(each -> act.strike(player, each, 215));
				act.blast(player, player.position(), GOLD, 4, 8, 180, hit -> {
				});
				Acts.sound(player, "item.trident.throw", 1.2, 1.2);
			})), DAMAGE, 178, STRENGTH, 85, SPEED, 10);
		kit.gear("longestday_sarsen_maul", "Sarsen Maul", ItemKind.MACE, false, "A round stone in a sling of withies. It is the only tool here that was not made for the stones.",
			List.of(Kit.click("Ring the Stone", 70, 12, "You bring it down and a ring runs out six blocks. Everything in it is cut for 255 and thrown back. For three seconds you have 100 more Defense.", player -> {
				act.blast(player, player.position(), 0x8E8E86, 6, 10, 255, hit -> hit.forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Vec3 away = each.position().subtract(player.position()).normalize();
						each.setDeltaMovement(away.x * 1.0, 0.3, away.z * 1.0);
						each.needsSync = true;
					}
				}));
				act.buff(player, "longestday_ring", 3, DEFENSE, 100);
				Acts.sound(player, "block.bell.use", 1.4, 0.5);
			})), DAMAGE, 215, STRENGTH, 95, DEFENSE, 15);
		kit.gear("longestday_dew_lens", "Dew Lens", ItemKind.STAFF, false, "One bead of dew on a leaf stalk, held up to a sun that has not moved. It is as warm as it ought to be.",
			List.of(Kit.click("Burn Point", 80, 14, "A bead of dew is held up to the sun. After a second the spot you look at, three blocks wide, takes 320 and everything in it glows for four seconds.", player -> {
				Vec3 at = Acts.aim(player, 20);
				act.blast(player, at, 0xFFE9A0, 3, 20, 320, hit -> hit.forEach(each -> Acts.effect(each, MobEffects.GLOWING, 4, 0)));
				Acts.sound(player, "block.amethyst_block.chime", 1.2, 1.6);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "longestday_antler_pick", "Antler Pick", "Red deer antler, the brow tine worn smooth. Somebody knew how deep to dig and nothing else.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "longestday_flint_axe", "Flint Axe", "Ground edge and a split haft. It has been used on exactly one tree.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "longestday_blade_shovel", "Blade Shovel", "The shoulder blade of an ox with a handle through the hole. It was how it was done.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "longestday_flint_sickle", "Flint Sickle", "Flint teeth set in a curve of bone. The teeth are sharp and the bone is still pale.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "longestday_pond_line", "Pond Line", "A hazel wand and a horsehair line. Dew ponds do not have fish. This one has been checked.", null, INTELLIGENCE, 20);

		kit.charm("longestday_harebell", "Harebell", Items.AMETHYST_SHARD, "It grows on the downs and bends in the wind. There is no wind.",
			"While you can see the sky you mend 2% of your health every five seconds.", player -> {
				if (player.level().canSeeSky(player.blockPosition()) && Acts.every(player, "longestday_harebell", 5)) {
					Acts.heal(player, 0.02);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("longestday_shade_coin", "Shade Coin", Items.IRON_NUGGET, "Cold on one side and warm on the other. It stays that way whichever side you hold up.",
			"While you are under a roof or a stone you have 80 more Defense.", player -> {
				if (!player.level().canSeeSky(player.blockPosition())) {
					act.buff(player, "longestday_shade", 1.5, DEFENSE, 80);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("longestday_tea_flask", "Flask of Tea", Items.HONEY_BOTTLE, "Hot when it was poured and hot now. Somebody was told to wait up and came prepared.", "Drink",
			"Heals 12% of your health and gives 60 more Intelligence and 25 more Speed for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.12);
				act.buff(player, "longestday_tea_flask", 30, INTELLIGENCE, 60, SPEED, 25);
			}, "minecraft:glass_bottle", 1, "minecraft:sugar", 1);
		kit.food("longestday_sandwich", "Sunrise Sandwich", Items.BREAD, "Egg and cress, cut in triangles. It was made for the moment the sun came up and it is very fresh.", "Eat",
			"Heals 35% of your health and gives 40 more Defense for 20 seconds.", 25, player -> {
				Acts.heal(player, 0.35);
				act.buff(player, "longestday_sandwich", 20, DEFENSE, 40);
			}, "minecraft:bread", 1, "minecraft:egg", 1);
		kit.odd("longestday_folding_chair", "Folding Chair", Items.STICK, "The kind with a striped seat. It says it will be a minute and it means it.",
			Kit.click("Wait Up", 50, 30, "You sit down. For six seconds you cannot move, you have 150 more Defense and you mend 12% of your health. Everything within five blocks is slowed.", player -> {
				Acts.heal(player, 0.12);
				act.buff(player, "longestday_chair", 6, DEFENSE, 150);
				Acts.effect(player, MobEffects.SLOWNESS, 6, 8);
				Gear.nearby(player.level(), player.position(), 5, Gear.enemies(player)).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 40, 120);
					}
				});
				Sfx.circle(player.level(), player.position().add(0, 0.3, 0), 5, ParticleTypes.CLOUD, 30);
				Acts.sound(player, "block.wool.place", 1.2, 0.7);
			}));

		creatures(kit);
		site("longestday_barrow", "The Barrow", 4, "longestday_shade", "longestday_shade", "longestday_sitter");
		site("longestday_dewpond_hut", "The Dew Pond Hut", 3, "longestday_sitter", "longestday_sitter", "longestday_shade");
		site("longestday_hide", "The Watchers' Hide", 3, "longestday_shade", "longestday_sitter", "longestday_sitter");
		site("longestday_early_bird", "The Early Bird", 3, "longestday_sitter", "longestday_shade", "longestday_sitter");
		kit.loot("longestday_barrow", Loot.drop("minecraft:bone", 3, 8, 0.7), Loot.drop("longestday_sandwich", 1, 2, 0.5), Loot.rare("longestday_harebell", 0.02));
		kit.loot("longestday_dewpond_hut", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("longestday_tea_flask", 1, 3, 0.6), Loot.rare("longestday_shade_coin", 0.02));
		kit.loot("longestday_hide", Loot.drop("minecraft:glass_bottle", 2, 5, 0.7), Loot.drop("longestday_sandwich", 1, 3, 0.6));
		kit.loot("longestday_early_bird", Loot.drop("minecraft:feather", 3, 9, 0.8), Loot.drop("longestday_sandwich", 1, 2, 0.5), Loot.drop("longestday_tea_flask", 1, 2, 0.4), Loot.rare("longestday_harebell", 0.02));
		kit.loot("longestday_sunless_ring", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("longestday_tea_flask", 2, 4, 0.8));
	}

	private void creatures(Kit kit) {
		sitter = kit.creature(MobType.define("longestday_sitter", EntityTypes.ZOMBIE).name("Sitter").hp(24).speed(0.8).every(80, mob -> {
			// It stops where it is, pours something hot and drinks it. The cup is never empty.
			if (mob.getTarget() != null && mob.getRandom().nextInt(3) == 0) {
				Sfx.burst((ServerLevel) mob.level(), mob.position().add(0, 1.6, 0), ParticleTypes.CLOUD, 6, 0.05);
				mob.setDeltaMovement(0, 0, 0);
				mob.heal(4f);
			}
		}), Look.suit("longestday_sitter").withHead());
		shade = kit.creature(MobType.define("longestday_shade", EntityTypes.HUSK).name("Shade").hp(20).speed(0.95).every(100, mob -> {
			// It marks a cold circle under whoever it is after and leaves it there. Step out of it.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 144) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 3, 32, DEW).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 3) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0));
					}
				});
				Acts.sound(mob, "block.powder_snow.step", 1.2, 0.7);
			}
		}), Look.suit("longestday_shade").withHead());
		MobType steward = kit.creature(MobType.define("longestday_steward", EntityTypes.VINDICATOR).name("Steward").hp(44).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:lantern").every(60, mob -> {
				// It points the lantern down a long line and the light comes along it a moment later. Step off the line.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 400) {
					Vec3 from = mob.position(), to = player.position();
					Telegraph.line((ServerLevel) mob.level(), from, to, 2.0, 36, GOLD).onFire(() -> {
						if (player.isAlive() && near(from, to, player.position()) <= 1.6) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.09).knockback(0));
						}
					});
					Acts.sound(mob, "block.lantern.place", 1.2, 0.8);
				}
			}), Look.suit("longestday_steward").withHead());
		local(sitter, 6);
		local(shade, 4);
		hunter(steward);
		body = kit.creature(CopyBoss.body("longestday_late_shadow", "The Late Shadow", EntityTypes.ZOMBIE, 2.4), null);
	}

	/** How far a point is from the line between two others. */
	private static double near(Vec3 a, Vec3 b, Vec3 p) {
		Vec3 ab = b.subtract(a);
		double len = ab.lengthSqr();
		double t = len < 1.0E-6 ? 0 : Math.clamp(p.subtract(a).dot(ab) / len, 0, 1);
		return a.add(ab.scale(t)).distanceTo(p);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new TheLateShadow(this, level, centre, participants);
	}

	/**
	 * The Late Shadow: the shadow of the tallest arch, with nowhere to go because the sun never moves on. It walks a ring round the
	 * room the wrong way and takes very little harm while it does. Whoever carries a light near it drives it on, away from the light.
	 * Drive it round to the west side and it lies down at last, and for ten seconds it is only a shadow and takes a great deal. It gets
	 * up again and walks on. Its moves are long lines and cold rings, and in the second half the sun slips and everything is dark but a
	 * small round patch of light.
	 */
	private static final class TheLateShadow extends CopyBoss {
		private static final double ROUND = 15;
		private final Move lieDown;
		private double angle = Math.PI / 2;
		private long flatUntil;
		private long nextLie;

		TheLateShadow(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("longestday_harebell", 0.06), rare("longestday_shade_coin", 0.06));
			selfMoving();
			basicAttack(pct(8), 1.8);
			lieDown = lieDown();
			move(circles("Cold Dew", DEW, 3.2, 12, null, target -> {
				List<Vec3> spots = new java.util.ArrayList<>(everyone());
				spots.addAll(round(target.position(), 4, 5.5, boss().getRandom().nextDouble() * 6));
				return spots;
			}).when(f -> !flat()), 1.5, 9);
			move(lanes("Stretch", DUSK, 3.0, 12, target -> {
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(boss().position()));
				return List.of(boss().position(), boss().position().add(way.scale(26)));
			}).when(f -> !flat()), 1.4, 9);
			move(noonFold().when(f -> !flat()), 1.6, 12);
			move(lengthen().when(f -> !flat()), 1.8, 14);
			move(dusk().fromPhase(2).when(f -> !flat()), 2.0, 22);
			phase(0.6, () -> {
				say("&7The sun slips a hand's breadth. Every stone leans a little further west.");
				call(shade, 2, 10);
			});
			phase(0.3, () -> {
				say("&7The shadow has stopped looking where it is going.");
				call(sitter, 2, 10);
			});
		}

		private boolean flat() {
			return level().getGameTime() < flatUntil;
		}

		@Override
		protected double damageTakenScale() {
			return flat() ? 1.7 : 0.4;
		}

		/** Anybody who is holding a light or burning counts as a lamp. */
		private static boolean carriesLight(ServerPlayer player) {
			return player.isOnFire() || isLight(player.getMainHandItem()) || isLight(player.getOffhandItem());
		}

		private static boolean isLight(ItemStack stack) {
			return stack.is(Items.TORCH) || stack.is(Items.SOUL_TORCH) || stack.is(Items.LANTERN) || stack.is(Items.SOUL_LANTERN) || stack.is(Items.CAMPFIRE);
		}

		@Override
		protected void tickBody() {
			super.tickBody();
			Mob mob = boss();
			long now = level().getGameTime();
			if (flat()) {
				if (now % 10 == 0) {
					Acts.effect(mob, MobEffects.GLOWING, 1, 0);
					Sfx.circle(level(), mob.position().add(0, 0.2, 0), 4, ParticleTypes.END_ROD, 24);
				}
				mob.setDeltaMovement(0, Math.min(0, mob.getDeltaMovement().y), 0);
				return;
			}
			if (now % 2 != 0) {
				return;
			}
			Vec3 at = mob.position();
			ServerPlayer lit = null;
			double best = 18 * 18;
			for (ServerPlayer player : present()) {
				double d = player.distanceToSqr(at);
				if (carriesLight(player) && d < best) {
					best = d;
					lit = player;
				}
			}
			double step = -0.01;
			if (lit != null) {
				double speed = 0.04;
				Vec3 a = spot(angle + speed), b = spot(angle - speed);
				step = a.distanceToSqr(lit.position()) > b.distanceToSqr(lit.position()) ? speed : -speed;
			}
			angle += step;
			Vec3 to = spot(angle);
			Vec3 way = to.subtract(at);
			mob.teleportTo(to.x, at.y, to.z);
			mob.setDeltaMovement(0, Math.min(0, mob.getDeltaMovement().y), 0);
			float yaw = (float) Math.toDegrees(Math.atan2(-way.x, way.z));
			mob.setYRot(yaw);
			mob.setYBodyRot(yaw);
			mob.setYHeadRot(yaw);
			double fromWest = Math.abs(Math.atan2(Math.sin(angle - Math.PI), Math.cos(angle - Math.PI)));
			if (fromWest < 0.22 && now >= nextLie) {
				nextLie = now + 20 * 45;
				castNext(lieDown);
			}
		}

		private Vec3 spot(double a) {
			return new Vec3(centre().x + Math.cos(a) * ROUND, boss().getY(), centre().z + Math.sin(a) * ROUND);
		}

		/** It reaches the west side and lies down. For ten seconds it glows and is only a shadow. */
		private Move lieDown() {
			return Move.of("Lie Down", (fight, target, windup) -> {
				flatUntil = level().getGameTime() + 20 * 10;
				say("&7The shadow lies down at last. It is only a shadow now.");
				Sfx.circle(level(), boss().position().add(0, 0.2, 0), 6, ParticleTypes.END_ROD, 40);
				Acts.sound(boss(), "block.beacon.deactivate", 2, 0.6);
			});
		}

		/** A ring is marked round it, and whoever is standing in it is struck. The ground right against it and the ground well away are safe. */
		private Move noonFold() {
			return Move.of("Noon Fold", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Telegraph mark = Telegraph.ring(level(), at, 2.6, 9, windup, DUSK);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(16), 0.8, at);
					Sfx.circle(level(), at.add(0, 0.3, 0), 7, ParticleTypes.POOF, 30);
					Acts.sound(boss(), "block.bell.resonate", 2, 0.5);
				});
			});
		}

		/** The shadows of five stones fall across the floor from the east, one after another from the north. Stand between two of them. */
		private Move lengthen() {
			return Move.of("Lengthen", (fight, target, windup) -> {
				Vec3 mid = centre();
				for (int i = 0; i < 5; i++) {
					Vec3 from = new Vec3(mid.x + 24, mid.y, mid.z + (i - 2) * 6.5), to = new Vec3(mid.x - 24, mid.y, mid.z + (i - 2) * 6.5);
					Telegraph mark = Telegraph.line(level(), from, to, 3.6, windup + i * 14, GOLD);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(15), 0.6, from);
						Sfx.line(level(), from.add(0, 0.5, 0), to.add(0, 0.5, 0), ParticleTypes.CLOUD, 2.5);
					});
				}
				Acts.sound(boss(), "block.beacon.activate", 2, 0.6);
			});
		}

		/** The sun slips. The whole room is struck except one small round patch of light somewhere near the middle. Get into the gold. */
		private Move dusk() {
			return Move.of("Dusk", (fight, target, windup) -> {
				double a = boss().getRandom().nextDouble() * Math.PI * 2;
				Vec3 lamp = centre().add(Math.cos(a) * 8, 0, Math.sin(a) * 8);
				Telegraph mark = Telegraph.ring(level(), lamp, 6.0, 40, windup, GOLD);
				Acts.sound(boss(), "block.beacon.deactivate", 3, 0.5);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(24), 0.6, lamp);
					Acts.sound(boss(), "block.bell.resonate", 3, 0.5);
				});
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState trail = Blk.of("black_concrete"), glass = Blk.of("black_stained_glass"), rim = Blk.of("gray_concrete");
			Body arch = Body.on(boss())
				.block(trail, -3.4, 0.1, 0, 2.4f, 0.2f, 15f).block(trail, 3.4, 0.1, 0, 2.4f, 0.2f, 15f).block(trail, 0, 0.1, 6.6, 9.2f, 0.2f, 2.4f)
				.block(rim, -3.4, 0.22, 0, 2.7f, 0.05f, 15.3f).block(rim, 3.4, 0.22, 0, 2.7f, 0.05f, 15.3f)
				.block(glass, -3.4, 3.0, 5.6, 1.6f, 6.0f, 1.6f).block(glass, 3.4, 3.0, 5.6, 1.6f, 6.0f, 1.6f).block(glass, 0, 6.4, 5.6, 8.8f, 1.6f, 1.8f)
				.block(glass, 0, 1.6, -4.0, 0.8f, 3.2f, 0.8f);
			arch.start();
			onCleanup(arch::stop);
		}
	}
}
