package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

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
import com.civilcraft.world.copies.piece.MeadHall;
import com.civilcraft.world.copies.piece.SetPiece;
import com.civilcraft.world.copies.valhalla.Zones;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy G2, Valhalla. Subject: a pub sign that reads Valhalla, hung over a door nobody opens. The void took the sign and built what a
 * sign like that must be over, from what it heard in a drunk's telling at closing time: a hall of the slain with a roof of shields,
 * doors, long tables and fighters in the yard. It got the numbers wrong. The roof is too regular, the doors never pair and the feast
 * repeats. Round the hall the land is steep black pine fells, deep fjords between cliffs and a flat field of grass laid in rows.
 */
public final class Valhalla extends Copy {
	private static final String[] PARTS = {"ash_fell", "fjord_reach", "shield_field", "iron_wood"};
	private static final int BRONZE = 0xD0A04C;
	private static final int RIME = 0x8AB4D2;
	private static final int RUNE = 0x8AD8FF;
	private static final Map<UUID, Integer> BACKS = new HashMap<>();
	private static Acts acts;
	private static MobType fallen;
	private static MobType brother;
	private static MobType body;

	public Valhalla() {
		super(Letter.G, 2, "Valhalla", 0xB9893A);
	}

	@Override
	public String subject() {
		return "a pub sign that reads Valhalla, hung over a door nobody opens";
	}

	@Override
	public String arrival() {
		return "Reading: cold. Woodsmoke, spilt drink and a long way off somebody singing the same line again.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:valhalla_ash", "cc:valhalla_turf", "cc:valhalla_hallstone");
	}

	@Override
	public String bossPlace() {
		return "valhalla_fighting_yard";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Fells(seed);
	}

	/**
	 * Four kinds of ground in cells about 300 blocks across. Ash fell is steep and black with pine, fjord reach is a plateau cut
	 * by deep inlets between cliffs and long ledges, shield field is flat and grassed in rows and iron wood is a forest of tall
	 * trees. Round the hall the ground is shield field and level, as the hall's own piece sets it.
	 */
	private static final class Fells extends Land {
		private static final int FIELD = 112;
		private static final int SEA = 78;
		private static final int NEAR_HALL = 460;
		private final BlockState bed = b("bedrock"), ash = b("cc:valhalla_ash"), turf = b("cc:valhalla_turf"), hallstone = b("cc:valhalla_hallstone"),
			shield = b("cc:valhalla_shield"), water = b("water"), air = b("air"), deepslate = b("deepslate"), pineLog = b("dark_oak_log[axis=y]"),
			pineLeaves = b("spruce_leaves[persistent=true]"), ironLog = b("polished_basalt[axis=y]"), ironLeaves = b("oak_leaves[persistent=true]"),
			grass = b("short_grass"), fern = b("fern"), fence = b("spruce_fence"), moss = b("moss_block"), stripped = b("stripped_spruce_log[axis=y]"),
			slate = b("polished_blackstone"), berries = b("sweet_berry_bush[age=3]");
		private final SetPiece hall;

		Fells(long seed) {
			super(seed);
			hall = MeadHall.hall(seed, FIELD, new MeadHall.Palette(hallstone, shield, turf, ash));
			Zones.set(hall);
		}

		@Override
		public int seaLevel() {
			return SEA + 1;
		}

		@Override
		public List<SetPiece> pieces() {
			return List.of(hall);
		}

		private int kind(int x, int z) {
			if (Math.hypot(x - hall.x, z - hall.z) < NEAR_HALL) {
				return 2;
			}
			return (int) (Noise.cell(seed ^ 1, x, z, 300).roll(1) * 4);
		}

		/** The land's own height before the hall is set on it. */
		private int own(int x, int z) {
			Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 300);
			int kind = kind(x, z);
			double blend = Noise.step(2, 60, cell.edge());
			if (kind == 2 && Math.hypot(x - hall.x, z - hall.z) < NEAR_HALL) {
				blend = 1;
			}
			double plain = FIELD + 4 * Noise.layers(seed ^ 7, x, z, 200, 2);
			double h = switch (kind) {
				case 0 -> FIELD + 22 + 52 * Noise.ridge(seed ^ 8, x, z, 130) + 10 * Noise.layers(seed ^ 6, x, z, 60, 2);
				case 1 -> fjord(x, z);
				case 3 -> FIELD + 6 + 16 * Noise.layers(seed ^ 9, x, z, 150, 3);
				default -> FIELD + Math.round(Noise.at(seed ^ 10, x, z, 40) * 2.0);
			};
			double edge = Noise.mix(plain, h, blend);
			return (int) Math.round(edge);
		}

		/** A plateau 150 up with inlets cut straight down to the sea bed 40 blocks under the water, so the cliffs stand 80 to 150 high. */
		private double fjord(int x, int z) {
			double water = Noise.ridge(seed ^ 12, x + 40 * Noise.at(seed ^ 13, x, z, 90), z, 170);
			double cut = Noise.step(0.62, 0.7, water);
			double ledge = Noise.step(0.5, 0.56, water) * 0.35;
			double top = FIELD + 38 + 12 * Noise.layers(seed ^ 14, x, z, 80, 2);
			return Noise.mix(top - 28 * ledge, 36, cut);
		}

		@Override
		public int surface(int x, int z) {
			return hall.surface(x, z, own(x, z));
		}

		@Override
		public int biome(int x, int z) {
			return kind(x, z);
		}

		@Override
		public void column(Column c) {
			int top = own(c.x, c.z);
			int kind = kind(c.x, c.z);
			c.set(c.minY, bed);
			c.fill(c.minY + 1, c.minY + 14, deepslate);
			c.fill(c.minY + 15, top - 1, kind == 1 || kind == 0 ? hallstone : ash);
			// Overhangs and arches: pockets of air inside the fells and the fjord walls, always with a roof of six blocks over them.
			if (kind <= 1) {
				for (int y = top - 40; y < top - 6; y += 4) {
					if (y > c.minY + 16 && Noise.at(seed ^ 21, c.x, y, c.z, 22) > 0.58) {
						c.fill(y, y + 3, air);
					}
				}
			}
			if (top < SEA) {
				c.set(top, hallstone);
				c.fill(top + 1, SEA, water);
			} else if (kind == 2) {
				// Grass laid in rows: a band of turf four blocks wide, then a line of ash.
				c.set(top, Math.floorMod(c.x >> 2, 2) == 0 ? turf : ash);
			} else {
				c.set(top, kind == 0 ? ash : turf);
			}
		}

		@Override
		public void dress(Dresser d) {
			// Ash fell: black pine in rows down the slopes and a standing stone now and then.
			d.scatter(1.1, 0, (x, y, z) -> d.conifer(x, y, z, d.range(9, 16), d.range(2.2, 3.4), pineLog, pineLeaves));
			d.scatter(0.04, 0, (x, y, z) -> d.post(x, y, z, d.range(4, 8), hallstone));
			d.scatter(1.5, 0, (x, y, z) -> d.patch(x, y, z, 5, 10, fern));
			// Fjord reach: moss and berries on the ledges, boulders on the shore.
			d.scatter(1.2, 1, (x, y, z) -> d.patch(x, y, z, 6, 14, moss));
			d.scatter(0.4, 1, (x, y, z) -> d.patch(x, y, z, 4, 4, berries));
			d.scatter(0.3, 1, (x, y, z) -> d.blob(x, y, z, d.range(1.8, 3.2), d.range(1.2, 2.2), d.range(1.8, 3.2), 0.3, false, hallstone));
			// Shield field: short grass, and now and then a shield on a pole that nobody came back for.
			d.scatter(2.5, 2, (x, y, z) -> d.patch(x, y, z, 7, 18, grass));
			d.scatter(0.12, 2, (x, y, z) -> {
				d.post(x, y, z, 3, fence);
				d.set(x, y + 3, z, shield);
			});
			// Iron wood: tall trees, bare and black below and iron grey above.
			d.scatter(0.7, 3, (x, y, z) -> d.tree(x, y, z, d.range(12, 19), d.range(3.6, 5.2), ironLog, ironLeaves));
			d.scatter(1.0, 3, (x, y, z) -> d.patch(x, y, z, 5, 8, fern));
			d.scatter(0.1, 3, (x, y, z) -> d.blob(x, y, z, d.range(1.5, 2.4), 1.0, d.range(1.5, 2.4), 0.3, false, slate));
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("valhalla_ash", "Fell Ash", 0.8, 0, "Black soil of burnt pine and old hearths. It is cold to the hand and warm at the roots.");
		kit.block("valhalla_turf", "Even Turf", 0.6, 0, "Grass that grows as a lawn grows and not as grass does. Every blade is the length of the one next to it.");
		kit.block("valhalla_hallstone", "Hallstone", 2.4, 0, "Dark stone cut in long flat courses, with a line of knotwork along the edge of each. Somebody went round with a chisel and never stopped.");
		kit.block("valhalla_shield", "Shield Plate", 2.0, 0, "Round bronze with a boss in the middle. There are very many of them and none has a dent.");
		kit.ore("valhalla_bogiron", "Bog Iron", 0, 0, 170, 0, Items.RAW_COPPER, "Rust coloured lumps from the wet roots of the fells. The poor man's iron, which is the iron most men had.");
		kit.ore("valhalla_skaldsilver", "Skald Silver", 1, -30, 150, 0, Items.AMETHYST_SHARD, "Thin silver that runs through the turf like wire. It is hammered into rings and paid out for songs.");
		kit.ore("valhalla_rimesteel", "Rimesteel", 2, -64, 90, 1, Items.PRISMARINE_SHARD, "Blue grey metal that is white with frost on the day it is mined. It holds an edge and holds a grudge.");
		kit.ore("valhalla_hoardgold", "Hoard Gold", 3, -64, 40, 3, Items.RAW_GOLD, "Heavy yellow in round pieces, as if it had been poured for the purpose. Whatever is lying on it has been for a long time.");
		kit.part("valhalla_host_horn", "The Host's Horn", Items.GOAT_HORN, "A drinking horn with a gold rim, still full. It was passed to somebody who was never there to take it.");

		kit.armour("valhalla_wolfmail", "Wolf Mail", new String[] {"Nasal Helm", "Pelt Mantle", "Ring Greaves", "Lashed Boots"}, 0x53576B, 1.0,
				"Dark iron mail with a round bronze shield hung on each shoulder and a grey wolf pelt for a cape. The helm has a bar down the nose and a raven's wing for a crest.", DEFENSE, 45, HEALTH, 25)
			.two("Pelted. +45 Defense and +25 Health.", DEFENSE, 45, HEALTH, 25)
			.four("Pack: with three or more enemies within eight blocks you have 70 more Strength and 60 more Defense. Raven's Warning: a hit after ten quiet seconds makes everything within twelve blocks glow for four seconds and gives you 30 more Speed.", STRENGTH, 40)
			.always(player -> {
				if (Gear.nearby(player.level(), player.position(), 8, Gear.enemies(player)).size() >= 3) {
					act.buff(player, "valhalla_pack", 1.5, STRENGTH, 70, DEFENSE, 60);
				}
			})
			.on(1, Kit.onHurt("Raven's Warning", 10, "With the whole set worn, a hit after ten quiet seconds makes everything within twelve blocks glow for four seconds and gives you 30 more Speed.", (player, attacker) -> {
				if (Gear.setForm(player, "valhalla_wolfmail") <= 0) {
					return;
				}
				Gear.nearby(player.level(), player.position(), 12, Gear.enemies(player)).forEach(each -> Acts.effect(each, MobEffects.GLOWING, 4, 0));
				act.buff(player, "valhalla_warning", 4, SPEED, 30);
				Acts.sound(player, "entity.bat.takeoff", 1.2, 0.6);
			})).winged().make();

		kit.gear("valhalla_oathblade", "Oathblade", ItemKind.SWORD, true, "Pattern welded and sworn on. The runes in the fuller are the only ones in the hall that anybody can read and they say the same thing as the rest of the hall.",
			List.of(Kit.click("Oath Line", 60, 9, "A line of runes runs eighteen blocks ahead of you and three blocks wide. Everything on it is cut for 240, marked with a glow and made weaker for four seconds.", player -> {
				act.lance(player, RUNE, 18, 3, 240).forEach(each -> {
					Acts.effect(each, MobEffects.GLOWING, 4, 0);
					Acts.effect(each, MobEffects.WEAKNESS, 4, 1);
				});
				Acts.sound(player, "item.trident.throw", 1.2, 0.7);
			})), DAMAGE, 208, STRENGTH, 85, CRIT_DAMAGE, 50, SPEED, 6);
		kit.gear("valhalla_seax", "Seax", ItemKind.DAGGER, false, "A knife every man in the hall wears to table. It is for the meat, and for what comes up behind you.",
			List.of(Kit.onHit("Back Cut", 0, "A hit on something that is not looking at you cuts for 260 more.", (player, target) -> {
				if (target instanceof Mob mob && mob.getTarget() != player) {
					act.strike(player, target, 260);
					Acts.sound(player, "item.axe.scrape", 1.0, 1.4);
				}
			})), DAMAGE, 152, STRENGTH, 70, CRIT_CHANCE, 25, CRIT_DAMAGE, 65, SPEED, 14);
		kit.gear("valhalla_bearded_axe", "Bearded Axe", ItemKind.AXE, false, "The beard of the blade drops below the haft so the hook can take a shield rim. Its owner took a great many.",
			List.of(Kit.click("Hook and Haul", 65, 11, "Everything within seven blocks in front of you is cut for 215 and dragged to your feet.", player -> {
				Vec3 at = player.position();
				Gear.nearby(player.level(), at.add(player.getLookAngle().scale(3.5)), 4.5, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 215);
					if (!Gear.resistsControl(each)) {
						Vec3 pull = at.subtract(each.position()).normalize();
						each.setDeltaMovement(pull.x * 1.3, 0.25, pull.z * 1.3);
						each.needsSync = true;
					}
				});
				Acts.sound(player, "item.axe.strip", 1.2, 0.6);
			})), DAMAGE, 214, STRENGTH, 92, CRIT_CHANCE, 8);
		kit.gear("valhalla_boar_spear", "Boar Spear", ItemKind.SPEAR, false, "There are lugs under the blade so the boar stops on the shaft. A boar is a thing that does not stop for anything else.",
			List.of(Kit.click("Brace", 55, 10, "You plant the shaft. For four seconds you have 160 more Defense. Everything within three blocks is cut for 150 and thrown back.", player -> {
				act.buff(player, "valhalla_brace", 4, DEFENSE, 160);
				Gear.nearby(player.level(), player.position(), 3, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 150);
					if (!Gear.resistsControl(each)) {
						Vec3 away = each.position().subtract(player.position()).normalize();
						each.setDeltaMovement(away.x * 1.2, 0.3, away.z * 1.2);
						each.needsSync = true;
					}
				});
				Sfx.circle(player.level(), player.position().add(0, 0.3, 0), 3, ParticleTypes.CRIT, 24);
				Acts.sound(player, "item.trident.hit_ground", 1.2, 0.8);
			})), DAMAGE, 184, STRENGTH, 82, DEFENSE, 20, SPEED, 6);
		kit.gear("valhalla_galdr_staff", "Galdr Staff", ItemKind.STAFF, false, "A pole with rune plates and a raven on top that turns its head to see who has come. It is the raven that does the talking.",
			List.of(Kit.click("Raven Call", 80, 13, "Three ravens fly from the staff to the three nearest enemies within twenty blocks. Each is cut for 230 and glows for four seconds.", player -> {
				List<LivingEntity> near = new ArrayList<>(Gear.nearby(player.level(), player.position(), 20, Gear.enemies(player)));
				near.sort(java.util.Comparator.comparingDouble(each -> each.distanceToSqr(player)));
				near.stream().limit(3).forEach(each -> {
					Sfx.line(player.level(), player.position().add(0, 1.6, 0), each.position().add(0, 1, 0), ParticleTypes.SMOKE, 0.6);
					act.strike(player, each, 230);
					Acts.effect(each, MobEffects.GLOWING, 4, 0);
				});
				Acts.sound(player, "entity.bat.takeoff", 1.4, 0.5);
			})), DAMAGE, 86, INTELLIGENCE, 222);

		kit.tool(ItemKind.PICKAXE, "valhalla_thrall_pick", "Thrall's Pick", "A mattock for the long work. The hall was dug out by people who were not asked to the feast.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "valhalla_felling_axe", "Felling Axe", "A wide bit and a long haft for the black pine. It has felled the same tree several times.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "valhalla_turf_spade", "Turf Spade", "Square and flat, for cutting turf in strips of one length. The strips all came out the same.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "valhalla_reaping_hook", "Reaping Hook", "A long curved blade for the barley that goes in the mead. There was only ever one field of it.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "valhalla_fjord_line", "Fjord Line", "A bone reel and a long line for the deep water between the cliffs. Something at the bottom has been tugging it politely.", null, INTELLIGENCE, 20);

		kit.charm("valhalla_raven_feather", "Raven Feather", Items.FEATHER, "Black, with blue in it where the light catches. The raven it came from was not at all surprised to see you.",
			"Every six seconds everything within twelve blocks of you glows for two seconds.", player -> {
				if (Acts.every(player, "valhalla_raven_feather", 6)) {
					Gear.nearby(player.level(), player.position(), 12, Gear.enemies(player)).forEach(each -> Acts.effect(each, MobEffects.GLOWING, 2, 0));
				}
			}, HEALTH, 30, INTELLIGENCE, 25);
		kit.charm("valhalla_shield_boss", "Shield Boss", Items.COPPER_INGOT, "The bronze dome from the middle of a shield that was broken in the yard and put back together twice.",
			"While you hold a shield in either hand you have 90 more Defense.", player -> {
				if (player.getMainHandItem().is(Items.SHIELD) || player.getOffhandItem().is(Items.SHIELD)) {
					act.buff(player, "valhalla_boss", 1.5, DEFENSE, 90);
				}
			}, HEALTH, 35, STRENGTH, 15);
		kit.food("valhalla_mead", "Horn of Mead", Items.HONEY_BOTTLE, "Honey and water and something left to work. It has been in the horn a very long time and tastes as though it knows.", "Drink",
			"Heals 14% of your health and gives 50 more Strength and 30 more Speed for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.14);
				act.buff(player, "valhalla_mead", 30, STRENGTH, 50, SPEED, 30);
			}, "minecraft:honey_bottle", 1, "minecraft:wheat", 2);
		kit.food("valhalla_smoked_boar", "Smoked Boar", Items.COOKED_PORKCHOP, "The same boar. Every night it is eaten and every morning it is whole, and the hall has stopped remarking on it.", "Eat",
			"Heals 38% of your health and gives 50 more Defense for 20 seconds.", 25, player -> {
				Acts.heal(player, 0.38);
				act.buff(player, "valhalla_boar", 20, DEFENSE, 50);
			}, "minecraft:cooked_porkchop", 1, "minecraft:sweet_berries", 1);
		kit.odd("valhalla_pocket_runestone", "Pocket Runestone", Items.STONE_BUTTON, "A rune stone small enough to carry. It stands up wherever you set it and will not say what it is for.",
			Kit.click("Raise the Stone", 60, 18, "A stone rises where you look, up to twelve blocks away. Everything within four blocks of it is cut for 220 and slowed for three seconds.", player -> {
				Vec3 at = Acts.aim(player, 12);
				act.blast(player, at, RUNE, 4, 12, 220, hit -> hit.forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 50, 60);
					}
				}));
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 4, ParticleTypes.END_ROD, 30);
				Acts.sound(player, "block.stone.place", 1.4, 0.5);
			}));

		creatures(kit);
		site("valhalla_rune_ring", "The Rune Ring", 4, "valhalla_fallen", "valhalla_fallen", "valhalla_brother");
		site("valhalla_ship_grave", "The Ship Grave", 3, "valhalla_brother", "valhalla_fallen", "valhalla_fallen");
		site("valhalla_meadsmans_hut", "The Meadsman's Hut", 3, "valhalla_fallen", "valhalla_brother", "valhalla_brother");
		kit.loot("valhalla_rune_ring", Loot.drop("minecraft:bone", 3, 8, 0.7), Loot.drop("valhalla_smoked_boar", 1, 2, 0.5), Loot.rare("valhalla_raven_feather", 0.02));
		kit.loot("valhalla_ship_grave", Loot.drop("minecraft:iron_nugget", 4, 10, 0.7), Loot.drop("valhalla_mead", 1, 3, 0.5), Loot.rare("valhalla_shield_boss", 0.02));
		kit.loot("valhalla_meadsmans_hut", Loot.drop("minecraft:wheat", 3, 8, 0.7), Loot.drop("valhalla_mead", 1, 3, 0.6), Loot.drop("valhalla_smoked_boar", 1, 2, 0.5));
		kit.loot("valhalla_fighting_yard", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("valhalla_mead", 2, 4, 0.8));
	}

	private void creatures(Kit kit) {
		fallen = kit.creature(MobType.define("valhalla_fallen", EntityTypes.ZOMBIE).name("Fallen Fighter").hp(26).speed(0.85).every(80, mob -> {
			// It goes down and gets up again, once, a little worse for it. In the yard everybody does.
			if (mob.getTarget() != null && mob.getHealth() < mob.getMaxHealth() * 0.35f && !mob.entityTags().contains("valhalla_up")) {
				mob.addTag("valhalla_up");
				mob.heal(mob.getMaxHealth() * 0.5f);
				Sfx.burst((ServerLevel) mob.level(), mob.position().add(0, 1, 0), ParticleTypes.ASH, 14, 0.1);
				Acts.sound(mob, "entity.zombie.ambient", 1.2, 0.5);
			}
		}), Look.suit("valhalla_fallen").withHead());
		brother = kit.creature(MobType.define("valhalla_brother", EntityTypes.HUSK).name("Shield Brother").hp(34).speed(0.9).every(100, mob -> {
			// It brings its shield down on the ground at its own feet. Step out of the ring.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 49) {
				Vec3 at = mob.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 3.2, 28, BRONZE).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 3.2) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0.6));
					}
				});
				Acts.sound(mob, "item.shield.block", 1.2, 0.6);
			}
		}), Look.suit("valhalla_brother").withHead());
		MobType warden = kit.creature(MobType.define("valhalla_warden", EntityTypes.VINDICATOR).name("Raven Warden").hp(44).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:trident").every(70, mob -> {
				// It throws the spear down a long line and the line is marked first. Step off it.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 25 && player.distanceToSqr(mob) < 576) {
					Vec3 from = mob.position(), to = player.position();
					Telegraph.line((ServerLevel) mob.level(), from, to, 1.6, 30, RUNE).onFire(() -> {
						if (player.isAlive() && near(from, to, player.position()) <= 1.4) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.1).knockback(0));
						}
					});
					Acts.sound(mob, "item.trident.throw", 1.2, 0.7);
				}
			}), Look.suit("valhalla_warden").withHead());
		local(fallen, 6);
		local(brother, 4);
		hunter(warden);
		// Two things the hall keeps still for the trials: the wolf in its snare and the raven on its post. Neither is found out in the land.
		kit.creature(MobType.define("valhalla_snared_wolf", EntityTypes.WOLF).name("Snared Hunter").hp(30).speed(1.0), Look.wolf("valhalla_snared_wolf"));
		kit.creature(MobType.define("valhalla_raven", EntityTypes.PARROT).name("Hall Raven").hp(8).speed(1.0), Look.shell("valhalla_raven"));
		body = kit.creature(CopyBoss.body("valhalla_thrice_fallen", "The Thrice Fallen", EntityTypes.ZOMBIE, 3.2), null);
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
		return new TheThriceFallen(this, level, centre, participants);
	}

	/**
	 * The Thrice Fallen: the one fighter in the yard who has been struck down and got up so many times that he has grown. He takes
	 * little harm on his feet. Every so often he goes down on a knee for nine seconds and is only a man again, and then he rises with
	 * a ring that throws everything off. His moves are the yard's: axe lanes, shield rings that come twice, and in the second half a
	 * roof of shields falls in rows with one gap in it.
	 */
	private static final class TheThriceFallen extends CopyBoss {
		private final Move fall;
		private final Move rise;
		private long downUntil;
		private long nextFall;
		private boolean rising;

		TheThriceFallen(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("valhalla_raven_feather", 0.06), rare("valhalla_shield_boss", 0.06));
			basicAttack(pct(9), 1.7);
			fall = fall();
			rise = rise();
			nextFall = level.getGameTime() + 20 * 30;
			move(lanes("Axe Lanes", RIME, 3.0, 13, target -> {
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(boss().position()));
				List<Vec3> ends = new ArrayList<>();
				for (double turn : new double[] {-0.4, 0, 0.4}) {
					Vec3 aim = new Vec3(way.x * Math.cos(turn) - way.z * Math.sin(turn), 0, way.x * Math.sin(turn) + way.z * Math.cos(turn));
					ends.add(boss().position());
					ends.add(boss().position().add(aim.scale(24)));
				}
				return ends;
			}).when(f -> !down()), 1.5, 9);
			move(circles("Shield Rank", BRONZE, 3.4, 12, null, target -> {
				List<Vec3> spots = new ArrayList<>(everyone());
				spots.addAll(round(boss().position(), 4, 8, boss().getRandom().nextDouble() * 6));
				return spots;
			}).when(f -> !down()), 1.4, 9);
			move(again().when(f -> !down()), 1.5, 14);
			move(roof().fromPhase(2).when(f -> !down()), 1.8, 18);
			phase(0.6, () -> {
				say("&7He is up again. The yard is quiet. Somebody in the hall starts the song over.");
				call(fallen, 3, 10);
			});
			phase(0.3, () -> {
				say("&7He has stopped counting how many times.");
				call(brother, 2, 10);
			});
		}

		private boolean down() {
			return level().getGameTime() < downUntil;
		}

		@Override
		protected double damageTakenScale() {
			return down() ? 2.0 : 0.55;
		}

		@Override
		protected void tickBody() {
			super.tickBody();
			Mob mob = boss();
			long now = level().getGameTime();
			if (down()) {
				mob.setDeltaMovement(0, Math.min(0, mob.getDeltaMovement().y), 0);
				mob.getNavigation().stop();
				if (now % 10 == 0) {
					Acts.effect(mob, MobEffects.GLOWING, 1, 0);
					Sfx.circle(level(), mob.position().add(0, 0.2, 0), 4, ParticleTypes.END_ROD, 24);
				}
				if (!rising && now >= downUntil - 40) {
					rising = true;
					castNext(rise);
				}
				return;
			}
			if (now >= nextFall && now % 20 == 0) {
				nextFall = now + 20 * 55;
				rising = false;
				castNext(fall);
			}
		}

		/** He goes down on a knee. For nine seconds he is only a man and takes a great deal. */
		private Move fall() {
			return Move.of("Fall", (fight, target, windup) -> {
				downUntil = level().getGameTime() + 20 * 9;
				say("&7He goes down on one knee. It is not the first time.");
				Sfx.circle(level(), boss().position().add(0, 0.2, 0), 6, ParticleTypes.POOF, 40);
				Acts.sound(boss(), "entity.iron_golem.death", 2, 0.5);
			});
		}

		/** He gets up, and a ring goes out round his feet. Be well outside it. */
		private Move rise() {
			return Move.of("Rise Again", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Telegraph mark = Telegraph.circle(level(), at, 9, 38, RIME);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(22), 1.0, at);
					Sfx.circle(level(), at.add(0, 0.3, 0), 9, ParticleTypes.POOF, 50);
					Acts.sound(boss(), "block.anvil.land", 2, 0.5);
				});
			});
		}

		/** A shield ring under each of you comes down, and then the same ring comes down again two seconds later in the same place. */
		private Move again() {
			return Move.of("Again", (fight, target, windup) -> {
				for (Vec3 at : everyone()) {
					for (int pass = 0; pass < 2; pass++) {
						int delay = windup + pass * 44;
						Telegraph mark = Telegraph.circle(level(), at, 3.6, delay, pass == 0 ? BRONZE : RUNE);
						fight.mark(mark, () -> {
							fight.hit(mark, pct(13), 0.6, at);
							Acts.sound(boss(), "item.shield.break", 1.4, 0.7);
						});
					}
				}
				Acts.sound(boss(), "block.bell.use", 2, 0.6);
			});
		}

		/** Nine shields fall in three rows of three. Eight come down and one square is left open. Get into the gap. */
		private Move roof() {
			return Move.of("Roof of Shields", (fight, target, windup) -> {
				Vec3 mid = centre();
				int gap = boss().getRandom().nextInt(9);
				for (int i = 0; i < 9; i++) {
					if (i == gap) {
						Sfx.circle(level(), mid.add((i % 3 - 1) * 10, 0.3, (i / 3 - 1) * 10), 4.6, ParticleTypes.END_ROD, 28);
						continue;
					}
					Vec3 at = mid.add((i % 3 - 1) * 10, 0, (i / 3 - 1) * 10);
					Telegraph mark = Telegraph.circle(level(), at, 5.2, windup, BRONZE);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(19), 0.6, at);
						Sfx.circle(level(), at.add(0, 0.3, 0), 5, ParticleTypes.CRIT, 26);
					});
				}
				Acts.sound(boss(), "block.beacon.deactivate", 3, 0.5);
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState iron = Blk.of("iron_block"), dark = Blk.of("polished_blackstone"), bronze = Blk.of("raw_copper_block"), gold = Blk.of("gold_block"),
				fur = Blk.of("gray_wool"), wood = Blk.of("dark_oak_planks"), black = Blk.of("black_concrete"), edge = Blk.of("light_blue_concrete"), red = Blk.of("red_wool");
			Body man = Body.on(boss())
				.block(dark, -2.0, 0, 0, 2.6f, 5.0f, 3.0f).block(dark, 2.0, 0, 0, 2.6f, 5.0f, 3.0f)
				.block(iron, 0, 5.0, 0, 7.6f, 5.6f, 4.0f).block(fur, 0, 9.2, 0.2, 9.6f, 1.8f, 5.4f).block(fur, 0, 4.0, -2.9, 7.0f, 7.0f, 1.0f)
				.block(iron, -5.2, 6.0, 0, 2.4f, 4.6f, 2.6f).block(iron, 5.2, 6.0, 0, 2.4f, 4.6f, 2.6f)
				.block(iron, 0, 10.6, 0, 3.8f, 3.4f, 3.8f).block(gold, 0, 10.6, 1.9, 0.8f, 2.4f, 0.4f).block(bronze, 0, 14.0, 0, 4.2f, 0.7f, 4.2f)
				.block(black, 0, 14.5, 0, 0.8f, 1.8f, 3.6f)
				.block(bronze, -7.8, 4.2, 1.6, 0.9f, 6.4f, 6.4f).block(bronze, -7.8, 5.6, 1.6, 1.2f, 3.6f, 3.6f).block(gold, -8.3, 6.8, 1.6, 0.6f, 1.2f, 1.2f)
				.block(wood, 7.4, 1.0, 1.6, 0.8f, 11.0f, 0.8f).block(iron, 7.4, 10.6, 2.6, 0.8f, 2.8f, 3.6f).block(edge, 7.4, 10.2, 4.5, 0.4f, 3.2f, 0.4f)
				.block(red, 0, 4.6, 2.2, 1.2f, 3.0f, 0.4f);
			man.start();
			onCleanup(man::stop);
		}
	}
}
