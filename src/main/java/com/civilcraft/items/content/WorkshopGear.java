package com.civilcraft.items.content;

import static com.civilcraft.stats.Stat.CRIT_CHANCE;
import static com.civilcraft.stats.Stat.CRIT_DAMAGE;
import static com.civilcraft.stats.Stat.DAMAGE;
import static com.civilcraft.stats.Stat.DEFENSE;
import static com.civilcraft.stats.Stat.FARMING_FORTUNE;
import static com.civilcraft.stats.Stat.FORAGING_FORTUNE;
import static com.civilcraft.stats.Stat.HEALTH;
import static com.civilcraft.stats.Stat.HEALTH_REGEN;
import static com.civilcraft.stats.Stat.INTELLIGENCE;
import static com.civilcraft.stats.Stat.MINING_FORTUNE;
import static com.civilcraft.stats.Stat.MINING_SPEED;
import static com.civilcraft.stats.Stat.SPEED;
import static com.civilcraft.stats.Stat.STRENGTH;

import com.civilcraft.core.Tasks;
import com.civilcraft.items.Ability;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ItemTags;
import com.civilcraft.items.Look;
import com.civilcraft.items.Maces;
import com.civilcraft.items.Rarity;
import com.civilcraft.items.Recipe;
import com.civilcraft.items.Source;
import com.civilcraft.items.Trigger;
import com.civilcraft.items.ability.gather.Buffs;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.items.ability.slayer.PlayerState;
import com.civilcraft.stats.StatMap;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.DamageEvents;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.stats.damage.Strike;
import com.civilcraft.vfx.Sfx;
import java.util.List;
import java.util.UUID;
import java.util.function.Consumer;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;

/**
 * Ten more maces and the twenty things that go with them. Nothing new came through for these: each is made on site from what the first
 * copy and its lines already had, by people who needed one more thing to carry. A mace is still a weapon for people who fall a long way,
 * so each of the ten adds one idea to the fall: a stack, a tar, a lift, a depth, a run, a honey, a pull, a heat, a mooring and a saddle.
 * The rest are the materials they are made of, a few weapons, tools and charms of the same trades and the supplies that help them.
 */
final class WorkshopGear {
	/** Hits on one target inside this many ticks of each other add a stone to the Cairn Mace. */
	static final int CAIRN_WINDOW = 80;
	static final int CAIRN_MOST = 5;
	static final double CAIRN_PERCENT = 6;
	static final double PITCH_FIRE_PERCENT = 25;
	static final double DEPTH_PERCENT = 25;
	static final double RAM_PERCENT = 40;
	static final double SADDLE_PERCENT = 35;
	/** The most heat the Sinkhead Mace holds and how long it keeps it with no hit to feed it, in ticks. */
	static final int HEAT_MOST = 5;
	static final int HEAT_KEEP = 120;
	static final double HEAT_PERCENT = 80;
	static final double HEAT_REACH = 5;
	static final double WEDGE_PERCENT = 50;
	static final double WEDGE_BELOW = 0.3;
	private static final double LOADSTONE_REACH = 8;
	private static final double WICK_REACH = 6;
	private static final double SMOKE_REACH = 6;

	private static final class Pile {
		UUID target;
		int stones;
		long last;
	}

	private static final class Heat {
		int charge;
		long last;
	}

	private static final PlayerState<Pile> PILE = PlayerState.of(Pile::new);
	private static final PlayerState<Heat> HEAT = PlayerState.of(Heat::new);
	private static boolean hooked;

	private WorkshopGear() {
	}

	static void register() {
		Buffs.init();
		Maces.init();
		materials();
		maces();
		weapons();
		tools();
		charms();
		supplies();
		hooks();
		ItemTags.file("Improvised kit | Made on site", "cairn_mace", "pitchpot_mace", "bellows_mace", "crosscut_mace", "ram_mace", "sinkhead_mace",
			"hive_mace", "lodestone_mace", "mooring_mace", "outrider_mace", "wedge_knife", "scatterbow", "peg_spear", "wick_staff", "gad_pick",
			"barrel_axe", "dibber", "trail_spade", "tar_pitch", "bellows_leather", "vent_coil", "hive_wax", "lode_core");
		ItemTags.file("Field supplies | Made on site", "whetting_block", "smoke_pot", "trail_biscuit", "plumb_nail", "knuckle_ring", "heat_ward",
			"stirrup_charm");
	}

	// The rules the maces share

	/** What the Cairn Mace has stacked after this hit: one more stone for the same target soon enough, else none. */
	static int stonesAfter(boolean sameTarget, long ticksSince, int stones) {
		return sameTarget && ticksSince <= CAIRN_WINDOW ? Math.min(CAIRN_MOST, stones + 1) : 0;
	}

	/** What the Sinkhead Mace holds after a hit: one more charge, or one to start with when the old heat has gone. */
	static int heatAfter(int charge, long ticksSince) {
		return ticksSince > HEAT_KEEP ? 1 : Math.min(HEAT_MOST, charge + 1);
	}

	/** Percent added by the Wedge Knife to a target at this health. */
	static double wedgePercent(double health, double max) {
		return max > 0 && health < max * WEDGE_BELOW ? WEDGE_PERCENT : 0;
	}

	/** Percent added by the Crosscut Mace at this height. */
	static double depthPercent(double y, int seaLevel) {
		return y < seaLevel ? DEPTH_PERCENT : 0;
	}

	private static void hooks() {
		if (hooked) {
			return;
		}
		hooked = true;
		DamageEvents.BEFORE_HIT.register(WorkshopGear::onStrike);
	}

	private static void onStrike(Strike strike) {
		ServerPlayer player = strike.player();
		if (player == null || strike.kind() != Hit.Kind.MELEE || strike.source() == null || strike.source().getDirectEntity() != player) {
			return;
		}
		CustomItem held = CustomItems.of(player.getMainHandItem());
		if (held == null || Gear.weaponForm(player, held.id()) == 0) {
			return;
		}
		LivingEntity victim = strike.victim();
		switch (held.id()) {
			case "cairn_mace" -> {
				Pile pile = PILE.get(player);
				long now = Tasks.tick();
				pile.stones = stonesAfter(victim.getUUID().equals(pile.target), now - pile.last, pile.stones);
				pile.target = victim.getUUID();
				pile.last = now;
				strike.addPercent(pile.stones * CAIRN_PERCENT);
			}
			case "pitchpot_mace" -> {
				if (victim.isOnFire()) {
					strike.addPercent(PITCH_FIRE_PERCENT);
				}
			}
			case "crosscut_mace" -> strike.addPercent(depthPercent(player.getY(), player.level().getSeaLevel()));
			case "ram_mace" -> {
				if (player.isSprinting()) {
					strike.addPercent(RAM_PERCENT);
					strike.onLand(() -> {
						if (!Gear.resistsControl(victim)) {
							Damage.knockback(victim, player.position(), 1.6);
						}
					});
				}
			}
			case "outrider_mace" -> {
				if (player.getVehicle() instanceof LivingEntity) {
					strike.addPercent(SADDLE_PERCENT);
				}
			}
			case "wedge_knife" -> strike.addPercent(wedgePercent(victim.getHealth(), victim.getMaxHealth()));
			default -> {
			}
		}
	}

	// Materials

	private static void materials() {
		material("tar_pitch", "Tar Pitch", Rarity.COMMON, Items.COAL, "&7Boiled down from spruce and coal. It never quite sets.", 20);
		Costs.of(Recipe.shapeless("tar_pitch", 4), "minecraft:coal", 8, "minecraft:slime_ball", 2, "minecraft:spruce_log", 2).register();
		material("bellows_leather", "Bellows Leather", Rarity.UNCOMMON, Items.LEATHER, "&7Oiled until it folds like a lung. It holds a breath for hours.", 60);
		Costs.of(Recipe.shapeless("bellows_leather", 2), "minecraft:leather", 6, "enchanted_string", 1, "minecraft:copper_ingot", 2).register();
		material("vent_coil", "Vent Coil", Rarity.RARE, Items.COPPER_INGOT, "&7Cable wound round a heat sink. It is warm when you pick it up.", 1_500);
		Costs.of(Recipe.shapeless("vent_coil", 1), "bus_cabling", 6, "enchanted_redstone", 2, "minecraft:copper_ingot", 8).register();
		material("hive_wax", "Hive Wax", Rarity.UNCOMMON, Items.HONEYCOMB, "&7Rendered down and poured. Bees still come to it.", 80);
		Costs.of(Recipe.shapeless("hive_wax", 2), "minecraft:honeycomb", 16, "minecraft:sugar", 4).register();
		material("lode_core", "Lode Core", Rarity.RARE, Items.IRON_INGOT, "&7A lump of iron that points at the nearest thing alive.", 1_200);
		Costs.of(Recipe.shapeless("lode_core", 1), "enchanted_iron", 4, "minecraft:amethyst_shard", 8, "spectral_dust", 8).register();
	}

	private static void material(String id, String name, Rarity rarity, Item base, String lore, long sell) {
		CustomItem.of(id, name, ItemKind.MATERIAL, rarity)
			.look(Look.of(base).model("flat/" + id))
			.lore(lore)
			.source(Source.CRAFTED).sell(sell).register();
	}

	// Maces

	/** One mace: the smash every mace has and one idea of its own. */
	private static void mace(String id, String name, Rarity rarity, int tier, long sell, String lore, Object[] stats, Ability... own) {
		CustomItem item = CustomItem.of(id, name, ItemKind.MACE, rarity)
			.look(Look.of(Items.MACE).model(id))
			.stats(stats)
			.ability(Maces.smash());
		for (Ability ability : own) {
			item.ability(ability);
		}
		item.lore(lore).tier(tier).source(Source.CRAFTED).sell(sell).register();
	}

	private static void maces() {
		mace("cairn_mace", "Cairn Mace", Rarity.COMMON, 0, 140, "&7Three flat stones that were stacked when they were found.",
			new Object[] {DAMAGE, 58, STRENGTH, 8},
			Ability.of("Stack", Trigger.ON_HIT, "Each hit on the same target inside 4 seconds adds " + (int) CAIRN_PERCENT + "% to the next, up to " + CAIRN_MOST
				+ " stones. A new target knocks the pile down.", Gear::onEvents));
		Costs.of(Recipe.shapeless("cairn_mace", 1), "minecraft:cobblestone", 24, "minecraft:stick", 3, "minecraft:string", 2).register();

		mace("pitchpot_mace", "Pitchpot Mace", Rarity.COMMON, 0, 160, "&7A fired pot full of tar on a pole. The tar has not run out.",
			new Object[] {DAMAGE, 64, STRENGTH, 6},
			Ability.of("Pitch", Trigger.ON_HIT, "A hit slows the target by 30% for 3 seconds. Anything already on fire takes " + (int) PITCH_FIRE_PERCENT + "% more.", use -> {
				LivingEntity target = use.context().target();
				if (target == null) {
					return false;
				}
				Gear.slow(target, 30, 60);
				Sfx.burst(use.level(), target.position().add(0, target.getBbHeight() * 0.5, 0), ParticleTypes.SMOKE, 8, 0.03);
				return true;
			}));
		Costs.of(Recipe.shapeless("pitchpot_mace", 1), "minecraft:clay_ball", 12, "tar_pitch", 6, "minecraft:stick", 3).register();

		mace("bellows_mace", "Bellows Mace", Rarity.UNCOMMON, 1, 1_900, "&7A forge bellows on a handle. Nobody has seen it run out of air.",
			new Object[] {DAMAGE, 82, STRENGTH, 20, SPEED, 5},
			Ability.of("Gust", Trigger.RIGHT_CLICK, "Throws you high into the air from where you stand, so the next blow lands from a height.", WorkshopGear::gust)
				.mana(20).cooldown(8));
		Costs.of(Recipe.shapeless("bellows_mace", 1), "bellows_leather", 4, "minecraft:copper_ingot", 3, "enchanted_oak", 2, "minecraft:stick", 2).register();

		mace("crosscut_mace", "Crosscut Mace", Rarity.UNCOMMON, 1, 2_400, "&7A sledge off a mine face. The ore dust never washes out of the grain.",
			new Object[] {DAMAGE, 100, STRENGTH, 30, MINING_SPEED, 15},
			Ability.of("Crosscut", Trigger.ON_HIT, "Hits struck below sea level add " + (int) DEPTH_PERCENT + "%.", Gear::onEvents));
		Costs.of(Recipe.shapeless("crosscut_mace", 1), "enchanted_iron", 6, "minecraft:copper_ingot", 8, "enchanted_oak", 2, "enchanted_coal", 2).register();

		mace("ram_mace", "Ram Mace", Rarity.UNCOMMON, 1, 3_000, "&7The head is a ram's skull cast in iron. It likes a run up.",
			new Object[] {DAMAGE, 118, STRENGTH, 40, DEFENSE, 10},
			Ability.of("Charge", Trigger.ON_HIT, "A hit struck at a sprint adds " + (int) RAM_PERCENT + "% and throws the target back.", Gear::onEvents));
		Costs.of(Recipe.shapeless("ram_mace", 1), "enchanted_iron", 8, "chitin_plate", 6, "enchanted_oak", 2).register();

		mace("hive_mace", "Hive Mace", Rarity.UNCOMMON, 1, 3_400, "&7A comb that grew round a handle and set. The wasps have not found it yet.",
			new Object[] {DAMAGE, 105, STRENGTH, 25, FARMING_FORTUNE, 10},
			Ability.of("Honeyed", Trigger.ON_HIT, "A hit slows the target for 2 seconds and heals you for 2% of your max health.", use -> {
				LivingEntity target = use.context().target();
				if (target == null) {
					return false;
				}
				Gear.slow(target, 20, 40);
				Damage.heal(use.player(), Vitals.maxHp(use.player()) * 0.02);
				Sfx.burst(use.level(), target.position().add(0, target.getBbHeight() * 0.5, 0), ParticleTypes.FALLING_HONEY, 6, 0.02);
				return true;
			}));
		Costs.of(Recipe.shapeless("hive_mace", 1), "hive_wax", 8, "enchanted_oak", 3, "minecraft:honeycomb", 8, "enchanted_string", 1).register();

		mace("lodestone_mace", "Lodestone Mace", Rarity.RARE, 2, 18_000, "&7The head drags at every nail on the bench. It drags at the rest of you too.",
			new Object[] {DAMAGE, 150, STRENGTH, 45, INTELLIGENCE, 60},
			Ability.of("Draw In", Trigger.RIGHT_CLICK, "Pulls every enemy within " + (int) LOADSTONE_REACH + " blocks in toward you.", WorkshopGear::drawIn)
				.mana(40).cooldown(10));
		Costs.of(Recipe.shapeless("lodestone_mace", 1), "lode_core", 4, "enchanted_iron", 6, "spectral_dust", 16, "minecraft:amethyst_shard", 8).register();

		mace("outrider_mace", "Outrider Mace", Rarity.RARE, 2, 16_000, "&7A stirrup iron welded to a haft. It was made for one hand and a rein.",
			new Object[] {DAMAGE, 140, STRENGTH, 50, SPEED, 12},
			Ability.of("Saddle Blow", Trigger.ON_HIT, "Hits struck from the back of a mount add " + (int) SADDLE_PERCENT + "%.", Gear::onEvents));
		Costs.of(Recipe.shapeless("outrider_mace", 1), "enchanted_iron", 6, "minecraft:leather", 8, "storm_core", 2, "enchanted_oak", 2).register();

		mace("mooring_mace", "Mooring Mace", Rarity.RARE, 2, 15_000, "&7A bollard with the rope still on it. Whatever it was tied to has gone.",
			new Object[] {DAMAGE, 135, STRENGTH, 40, DEFENSE, 20},
			Ability.of("Hold Fast", Trigger.ON_HIT, "Each hit drags the target in to your feet and holds it nearly still for 1.5 seconds.", WorkshopGear::holdFast));
		Costs.of(Recipe.shapeless("mooring_mace", 1), "enchanted_iron", 6, "minecraft:iron_chain", 8, "enchanted_string", 4, "enchanted_cod", 2).register();

		mace("sinkhead_mace", "Sinkhead Mace", Rarity.EPIC, 3, 60_000, "&7A spent heat sink on a cable haft. It is still too warm to leave alone.",
			new Object[] {DAMAGE, 215, STRENGTH, 70, DEFENSE, 30},
			Ability.of("Stored Heat", Trigger.ON_HIT, "Each hit puts one charge of heat in the head, up to " + HEAT_MOST + ". It is lost after 6 seconds with no hit.", WorkshopGear::store),
			Ability.of("Vent", Trigger.RIGHT_CLICK, "Lets the stored heat go. Everything within " + (int) HEAT_REACH
			+ " blocks takes " + (int) HEAT_PERCENT + "% of a hit for every charge and burns for 3 seconds.", WorkshopGear::vent).cooldown(4));
		Costs.of(Recipe.shapeless("sinkhead_mace", 1), "spent_heat_sink", 6, "vent_coil", 4, "late_issue_plating", 8, "charged_capacitor", 1).register();
	}

	private static boolean gust(AbilityUse use) {
		ServerPlayer player = use.player();
		Vec3 motion = player.getDeltaMovement();
		player.resetFallDistance();
		player.setDeltaMovement(motion.x, 1.25, motion.z);
		player.connection.send(new ClientboundSetEntityMotionPacket(player));
		Sfx.burst(use.level(), player.position(), ParticleTypes.CLOUD, 14, 0.15);
		Sfx.play(use.level(), player.position(), SoundEvents.PISTON_EXTEND, 0.8f, 1.6f);
		return true;
	}

	private static boolean drawIn(AbilityUse use) {
		ServerPlayer player = use.player();
		ServerLevel level = use.level();
		List<LivingEntity> near = Gear.nearby(level, player.position(), LOADSTONE_REACH, Gear.enemies(player));
		if (near.isEmpty()) {
			return false;
		}
		for (LivingEntity enemy : near) {
			if (Gear.resistsControl(enemy)) {
				continue;
			}
			Vec3 pull = player.position().subtract(enemy.position());
			double far = pull.length();
			if (far > 1.5) {
				Vec3 toward = pull.scale(1 / far).scale(Math.min(1.6, 0.4 + far * 0.15));
				enemy.setDeltaMovement(toward.x, 0.25, toward.z);
				enemy.needsSync = true;
			}
		}
		Sfx.sphere(level, player.position().add(0, 1, 0), 3, ParticleTypes.ELECTRIC_SPARK, 24);
		Sfx.play(level, player.position(), SoundEvents.LODESTONE_COMPASS_LOCK, 1f, 0.6f);
		return true;
	}

	private static boolean holdFast(AbilityUse use) {
		LivingEntity target = use.context().target();
		ServerPlayer player = use.player();
		if (target == null || Gear.resistsControl(target)) {
			return false;
		}
		Vec3 gap = player.position().subtract(target.position());
		double far = Math.sqrt(gap.x * gap.x + gap.z * gap.z);
		if (far > 1.5) {
			Vec3 beyond = target.position().subtract(gap);
			Damage.knockback(target, beyond, Math.min(1.6, (far - 1) / 2.5));
		}
		Gear.slow(target, 90, 30);
		Sfx.play(use.level(), target.position(), SoundEvents.ANVIL_LAND, 0.6f, 1.6f);
		return true;
	}

	private static boolean store(AbilityUse use) {
		ServerPlayer player = use.player();
		Heat heat = HEAT.get(player);
		long now = Tasks.tick();
		heat.charge = heatAfter(heat.charge, now - heat.last);
		heat.last = now;
		Sfx.burst(use.level(), player.getEyePosition().add(player.getLookAngle()), ParticleTypes.SMALL_FLAME, 3 + heat.charge, 0.02);
		return true;
	}

	private static boolean vent(AbilityUse use) {
		ServerPlayer player = use.player();
		Heat heat = HEAT.get(player);
		long now = Tasks.tick();
		if (heat.charge <= 0 || now - heat.last > HEAT_KEEP) {
			heat.charge = 0;
			return false;
		}
		ServerLevel level = use.level();
		Vec3 at = player.position();
		Hit hit = Hit.melee(Damage.meleeBase(player) * HEAT_PERCENT / 100 * heat.charge);
		for (LivingEntity struck : Damage.area(level, at, HEAT_REACH, player, hit, Gear.enemies(player))) {
			struck.igniteForSeconds(3);
		}
		Sfx.circle(level, at.add(0, 0.4, 0), HEAT_REACH, ParticleTypes.FLAME, 36);
		Sfx.burst(level, at.add(0, 1, 0), ParticleTypes.LARGE_SMOKE, 8 + heat.charge * 4, 0.12);
		Sfx.play(level, at, SoundEvents.FIRECHARGE_USE, 1.2f, 0.6f);
		heat.charge = 0;
		return true;
	}

	// Weapons

	private static void weapons() {
		gear("wedge_knife", "Wedge Knife", ItemKind.DAGGER, Rarity.COMMON, Items.IRON_SWORD, 0, 180, "&7A felling wedge ground to a point. It likes a crack to start from.",
			new Object[] {DAMAGE, 36, CRIT_CHANCE, 6},
			Ability.of("Open the Seam", Trigger.ON_HIT, "Hits on a target below 30% health add " + (int) WEDGE_PERCENT + "%.", Gear::onEvents));
		Costs.of(Recipe.shapeless("wedge_knife", 1), "minecraft:iron_ingot", 8, "minecraft:stick", 2, "tar_pitch", 2).register();

		gear("scatterbow", "Scatterbow", ItemKind.BOW, Rarity.UNCOMMON, Items.BOW, 1, 3_600, "&7The string has a spare knot in it. The arrows split up on the way.",
			new Object[] {DAMAGE, 90, STRENGTH, 20, CRIT_DAMAGE, 12},
			Ability.of("Scatter", Trigger.ON_HIT, "An arrow also strikes every enemy within 2.5 blocks of its target for 30% of the hit.", use -> {
				LivingEntity target = use.context().target();
				if (target == null) {
					return false;
				}
				Hit splash = Hit.trueDamage(use.context().amount() * 0.3).ignoringIFrames();
				Damage.area(use.level(), target.position(), 2.5, use.player(), splash, entity -> entity != target && Gear.enemies(use.player()).test(entity));
				return true;
			}));
		Costs.of(Recipe.shapeless("scatterbow", 1), "enchanted_string", 4, "enchanted_oak", 3, "chitin_plate", 4, "minecraft:stick", 4).register();

		gear("peg_spear", "Peg Spear", ItemKind.SPEAR, Rarity.RARE, Items.STONE_SPEAR, 2, 9_000, "&7A surveyor's peg with a point on both ends. One of them is for finding things.",
			new Object[] {DAMAGE, 120, STRENGTH, 35, SPEED, 8},
			Ability.of("Mark", Trigger.ON_HIT, "A hit marks the target. It shows through walls for 10 seconds.", use -> {
				LivingEntity target = use.context().target();
				if (target == null) {
					return false;
				}
				target.addEffect(new MobEffectInstance(MobEffects.GLOWING, 200, 0, false, false));
				return true;
			}));
		Costs.of(Recipe.shapeless("peg_spear", 1), "enchanted_oak", 3, "enchanted_iron", 3, "minecraft:stick", 2, "minecraft:red_dye", 2).register();

		gear("wick_staff", "Wick Staff", ItemKind.STAFF, Rarity.RARE, Items.STICK, 2, 11_000, "&7A candle the size of a staff. It burns down and is never shorter.",
			new Object[] {DAMAGE, 40, INTELLIGENCE, 90},
			Ability.of("Light the Wick", Trigger.RIGHT_CLICK, "You and friends within " + (int) WICK_REACH
				+ " blocks heal 10% of max health and gain +15 Health Regen and +10 Defense for 10 seconds.", WorkshopGear::wick).mana(45).cooldown(18));
		Costs.of(Recipe.shapeless("wick_staff", 1), "lode_core", 2, "enchanted_oak", 4, "minecraft:candle", 1, "minecraft:honeycomb", 8).register();
	}

	private static boolean wick(AbilityUse use) {
		ServerPlayer player = use.player();
		ServerLevel level = use.level();
		Vec3 at = player.position();
		for (ServerPlayer other : level.players()) {
			if (other.distanceToSqr(at) <= WICK_REACH * WICK_REACH && Gear.friendly(player, other)) {
				Damage.heal(other, Vitals.maxHp(other) * 0.10);
				Buffs.give(other, "wick_light", StatMap.of(HEALTH_REGEN, 15, DEFENSE, 10), 200);
				Sfx.burst(level, other.position().add(0, 1.2, 0), ParticleTypes.SMALL_FLAME, 6, 0.02);
			}
		}
		Sfx.circle(level, at.add(0, 0.3, 0), WICK_REACH, ParticleTypes.SMALL_FLAME, 30);
		Sfx.play(level, at, SoundEvents.FIRECHARGE_USE, 0.8f, 1.5f);
		return true;
	}

	// Tools

	private static void tools() {
		gear("gad_pick", "Gad Pick", ItemKind.PICKAXE, Rarity.UNCOMMON, Items.STONE_PICKAXE, 1, 2_200, "&7A gad is a miner's wedge. This one grew a handle and a head.",
			new Object[] {MINING_SPEED, 55, MINING_FORTUNE, 8},
			Ability.of("Face Work", Trigger.PASSIVE, "+15 Mining Fortune while you hold it below sea level.", use -> {
				if (use.player().getY() >= use.player().level().getSeaLevel()) {
					return false;
				}
				Buffs.give(use.player(), "face_work", StatMap.of(MINING_FORTUNE, 15), 30);
				return true;
			}));
		Costs.of(Recipe.shapeless("gad_pick", 1), "enchanted_iron", 4, "minecraft:copper_ingot", 8, "minecraft:stick", 2, "enchanted_coal", 1).register();

		gear("barrel_axe", "Barrel Axe", ItemKind.TOOL_AXE, Rarity.UNCOMMON, Items.STONE_AXE, 1, 2_600, "&7A cooper's axe with the hoops still on the haft. It splits staves clean.",
			new Object[] {FORAGING_FORTUNE, 30, MINING_SPEED, 25});
		Costs.of(Recipe.shapeless("barrel_axe", 1), "enchanted_oak", 4, "enchanted_iron", 2, "minecraft:iron_chain", 2, "minecraft:stick", 2).register();

		gear("dibber", "Dibber", ItemKind.HOE, Rarity.UNCOMMON, Items.STONE_HOE, 1, 2_000, "&7A pointed stick for seed. Every hole it makes is the right depth.",
			new Object[] {FARMING_FORTUNE, 25},
			Ability.of("Dibble", Trigger.PASSIVE, "+12 Farming Fortune while you hold it standing on farmland.", use -> {
				if (!use.player().getBlockStateOn().is(Blocks.FARMLAND)) {
					return false;
				}
				Buffs.give(use.player(), "dibble", StatMap.of(FARMING_FORTUNE, 12), 30);
				return true;
			}));
		Costs.of(Recipe.shapeless("dibber", 1), "enchanted_oak", 2, "minecraft:iron_ingot", 4, "minecraft:wheat_seeds", 32).register();

		gear("trail_spade", "Trail Spade", ItemKind.SHOVEL, Rarity.RARE, Items.STONE_SHOVEL, 2, 7_500, "&7Cuts steps into a slope. The next person up always thanks you.",
			new Object[] {MINING_SPEED, 60, SPEED, 10});
		Costs.of(Recipe.shapeless("trail_spade", 1), "enchanted_iron", 4, "minecraft:stick", 2, "minecraft:leather", 2).register();
	}

	// Charms and supplies

	private static void charms() {
		charm("plumb_nail", "Plumb Nail", Items.IRON_NUGGET, 0, "&7A nail that hangs straight whatever it is hung from.", new Object[] {DEFENSE, 5, HEALTH, 6},
			"minecraft:iron_ingot", 6, "minecraft:string", 1);
		charm("knuckle_ring", "Knuckle Ring", Items.IRON_NUGGET, 1, "&7Beaten from a bolt and worn under the glove.", new Object[] {STRENGTH, 6, CRIT_DAMAGE, 5},
			"enchanted_iron", 2, "tainted_marrow", 4);
		charm("heat_ward", "Heat Ward", Items.COPPER_INGOT, 3, "&7A heat sink worn flat on the chest. The warmth goes somewhere else.", new Object[] {DEFENSE, 12, HEALTH, 15},
			"spent_heat_sink", 2, "bus_cabling", 2, "minecraft:leather", 2);
		charm("stirrup_charm", "Stirrup Charm", Items.GOLD_NUGGET, 2, "&7One stirrup off a saddle that was never found.", new Object[] {SPEED, 6, HEALTH_REGEN, 4},
			"enchanted_iron", 1, "minecraft:leather", 2);
	}

	private static void charm(String id, String name, Item base, int tier, String lore, Object[] stats, Object... cost) {
		CustomItem.of(id, name, ItemKind.RELIC, tier >= 3 ? Rarity.EPIC : tier == 2 ? Rarity.RARE : tier == 1 ? Rarity.UNCOMMON : Rarity.COMMON)
			.look(Look.of(base).model(id))
			.stats(stats)
			.lore(lore)
			.source(Source.CRAFTED).sell(120L << (tier * 3)).register();
		Costs.of(Recipe.shapeless(id, 1), cost).register();
	}

	private static void supplies() {
		supply("whetting_block", "Whetting Block", Items.FLINT, "&7A flat stone for the edge. Rub it down and the edge stays.", "Whet", "+25 Strength for 5 minutes.",
			player -> Buffs.give(player, "whetting_block", StatMap.of(STRENGTH, 25), 6_000), "minecraft:sand", 16, "minecraft:flint", 4, "minecraft:clay_ball", 4);
		supply("smoke_pot", "Smoke Pot", Items.CLAY_BALL, "&7Tar on a coal in a pot. Nothing living stays near it.", "Light", "Slows every enemy within " + (int) SMOKE_REACH
			+ " blocks by 45% for 6 seconds.", WorkshopGear::smoke, "minecraft:clay_ball", 8, "tar_pitch", 2, "minecraft:charcoal", 4);
		supply("trail_biscuit", "Trail Biscuit", Items.BREAD, "&7Baked hard enough to survive a fall. So is the crumb.", "Eat", "Heals 10% of your max health and gives +15 Speed for 2 minutes.",
			player -> {
				Damage.heal(player, Vitals.maxHp(player) * 0.10);
				Buffs.give(player, "trail_biscuit", StatMap.of(SPEED, 15), 2_400);
			}, "minecraft:wheat", 8, "minecraft:sugar", 4, "minecraft:egg", 1);
	}

	private static void smoke(ServerPlayer player) {
		ServerLevel level = player.level();
		for (LivingEntity enemy : Gear.nearby(level, player.position(), SMOKE_REACH, Gear.enemies(player))) {
			Gear.slow(enemy, 45, 120);
		}
		Sfx.burst(level, player.position().add(0, 0.5, 0), ParticleTypes.LARGE_SMOKE, 24, 0.15);
		Sfx.play(level, player.position(), SoundEvents.CAMPFIRE_CRACKLE, 1f, 0.8f);
	}

	private static void supply(String id, String name, Item base, String lore, String verb, String text, Consumer<ServerPlayer> use, Object... cost) {
		CustomItem.of(id, name, ItemKind.CONSUMABLE, Rarity.COMMON)
			.look(Look.of(base).model(id))
			.ability(Ability.of(verb, Trigger.RIGHT_CLICK, text + " Uses one.", ctx -> {
				use.accept(ctx.player());
				if (!ctx.player().isCreative()) {
					ctx.stack().shrink(1);
				}
				return true;
			}).cooldown(1))
			.lore(lore)
			.source(Source.CRAFTED).sell(30).register();
		Costs.of(Recipe.shapeless(id, 1), cost).register();
	}

	/** One plain weapon or tool: its model is named after its id. */
	private static void gear(String id, String name, ItemKind kind, Rarity rarity, Item base, int tier, long sell, String lore, Object[] stats, Ability... abilities) {
		CustomItem item = CustomItem.of(id, name, kind, rarity)
			.look(Look.of(base).model(id))
			.stats(stats);
		for (Ability ability : abilities) {
			item.ability(ability);
		}
		item.lore(lore).tier(tier).source(Source.CRAFTED).sell(sell).register();
	}

}
