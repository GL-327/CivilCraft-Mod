package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.items.Ability;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.Trigger;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.mobs.Loot;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.look.Look;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.DamageEvents;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Telegraph;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import com.civilcraft.world.copies.CopySites;
import com.civilcraft.world.copies.Kit;
import com.civilcraft.world.copies.Letter;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.piece.CrossingFar;
import com.civilcraft.world.copies.piece.CrossingLand;
import com.civilcraft.world.copies.piece.CrossingRoad;
import com.civilcraft.world.copies.piece.CrossingWorks;
import com.civilcraft.world.copies.piece.Elephant;
import com.civilcraft.world.copies.piece.SetPiece;
import com.civilcraft.world.structure.SiteLoot;
import eu.pb4.polymer.virtualentity.api.elements.DisplayElement;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Container;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.BarrelBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.SignBlockEntity;
import net.minecraft.world.level.block.entity.SignText;
import net.minecraft.world.level.block.entity.SignTextSlot;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.jspecify.annotations.Nullable;

/**
 * Copy E12, The Crossing. Subject: one inn sign from a lane in D-12, an elephant with a castle on his back, the paint blistered by the fire. The
 * void made what is on it at the size the sign said it was, and a road for it to be on the way along: up one wall of a mountain, six thousand
 * blocks and 360 high. {@link Procession} walks thirty seven of them up it. They are painted boards, whole from the side and hardly there from the
 * front, and people can ride in their castles. {@link SnowSlides} takes everybody else off the road now and then.
 */
public final class Crossing extends Copy {
	static final String ARMOUR = "crossing_hide";
	private static final String[] PARTS = {"frozen_lake", "the_wall", "high_snows", "valley_ice", "snow_woods"};
	private static final int GOLD = 0xE8B84C, GREY = 0x9A8A92, PINK = 0xD9A3A0, SNOW = 0xEFF5FB, RED = 0xB8322A;
	/** The land that was made last. */
	private static volatile @Nullable CrossingLand land;
	private static boolean hooked;
	private static MobType hand, dog, drift, ostler, body;
	/** Until when somebody is only painted, keeps warm from the inside or has a blister up, and how long they have been on the move. */
	private static final Map<UUID, Long> PAINTED = new HashMap<>(), WARM = new HashMap<>(), BLISTER = new HashMap<>();
	private static final Map<UUID, Stride> STRIDES = new HashMap<>();
	private static final Map<UUID, Double> HEALTHY = new HashMap<>();

	/** Where somebody was a second ago, for how many seconds they have kept moving and for how many they have stood. */
	private static final class Stride {
		Vec3 at = Vec3.ZERO;
		int runs, still;
	}

	public Crossing() {
		super(Letter.E, 12, "The Crossing", 0xC8A0A8);
	}

	@Override
	public String subject() {
		return "one inn sign from a lane in D-12, elephant with castle, paint blistered";
	}

	@Override
	public String arrival() {
		return "Reading: cold. Snow, old paint and something very large that is going uphill.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:crossing_granite", "cc:crossing_slate", "cc:crossing_gneiss");
	}

	@Override
	public String bossPlace() {
		return "crossing_bull_ring";
	}

	/** There is one highest turning place. */
	@Override
	public int bossRooms() {
		return 0;
	}

	@Override
	public List<Stand> bossStands() {
		CrossingLand l = land;
		if (l == null) {
			return List.of();
		}
		Vec3 at = CrossingRoad.round(4);
		return List.of(new Stand(bossPlace(), l.x + (int) at.x, l.z + (int) at.z, 0));
	}

	/** What stands where the road says: the inn at the top and a halt in the middle of every other turning place. */
	@Override
	public List<Stand> stands() {
		CrossingLand l = land;
		if (l == null) {
			return List.of();
		}
		List<Stand> all = new ArrayList<>();
		// It hangs over a hole twelve deep.
		all.add(new Stand("crossing_inn", l.x + CrossingLand.YARD_X, l.z + CrossingLand.YARD_Z, 0, 12));
		String[] halts = {"crossing_mounting_block", "crossing_trough", "crossing_camp", "crossing_fodder"};
		for (int bend = 0; bend < halts.length; bend++) {
			Vec3 at = CrossingRoad.round(bend);
			all.add(new Stand(halts[bend], l.x + (int) at.x, l.z + (int) at.z, 0));
		}
		return all;
	}

	@Override
	public @Nullable BlockPos subjectSite(CopySites sites) {
		CopySites.Placed inn = sites.standing("crossing_inn");
		return inn == null ? super.subjectSite(sites) : inn.zone("subject");
	}

	@Override
	public @Nullable BlockPos postSite(CopySites sites) {
		CopySites.Placed camp = sites.standing("crossing_camp");
		return camp == null ? super.postSite(sites) : camp.zone("post");
	}

	@Override
	public Land land(long seed, Ground original) {
		int[] at = SetPiece.spot(seed, 14, 60, 400);
		CrossingLand made = new CrossingLand(seed, at[0], at[1], new CrossingLand.Palette(Blk.of("cc:crossing_granite"), Blk.of("cc:crossing_slate"), Blk.of("cc:crossing_gneiss"), Blk.of("cc:crossing_rime"),
			Blk.of("cc:crossing_firn"), Blk.of("cc:crossing_trod"), new BlockState[] {Blk.of("cc:crossing_blister_tin_ore"), Blk.of("cc:crossing_cliffcopper_ore"), Blk.of("cc:crossing_highpass_silver_ore"), Blk.of("cc:crossing_tuskstone_ore")}));
		land = made;
		// This takes a while the first time, and nobody waits for it here.
		CrossingFar.sheets();
		return made;
	}

	@Override
	public @Nullable BlockPos arrivalHint() {
		CrossingLand l = land;
		return l == null ? null : new BlockPos(l.x + CrossingLand.ARRIVAL_X, 0, l.z + CrossingLand.ARRIVAL_Z);
	}

	/** Whoever has just come in should have time to look up. */
	@Override
	public double calm() {
		return 56;
	}

	// once a second

	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		CrossingLand l = land;
		if (l == null) {
			return;
		}
		beheld(player, level);
		nooks(player, level, l);
		wrong(player, level, l);
	}

	/** The column, the snow that comes down and the hole at the last turn are there for whoever only looks on as well. */
	@Override
	public void beheld(ServerPlayer player, ServerLevel level) {
		CrossingLand l = land;
		if (l != null) {
			Procession.wake(level, l);
			SnowSlides.wake(level, l);
			FeatherHole.wake(level, l);
		}
	}

	/** Writes on the signs and fills the barrels the first time somebody comes near. A barrel that has been seen to stands the other way up. */
	private static void nooks(ServerPlayer player, ServerLevel level, CrossingLand l) {
		for (CrossingWorks.Nook nook : l.works.nooks()) {
			BlockPos at = nook.at().offset(l.x, 0, l.z);
			if (Math.abs(player.getX() - at.getX()) > 40 || Math.abs(player.getZ() - at.getZ()) > 40 || !level.isLoaded(at)) {
				continue;
			}
			if (nook.kind().equals("sign")) {
				if (level.getBlockEntity(at) instanceof SignBlockEntity sign && !sign.isWaxed()) {
					SignText.Mutable text = sign.getText(SignTextSlot.FRONT).asMutable();
					for (int i = 0; i < Math.min(4, nook.lines().size()); i++) {
						text.setLine(i, Component.literal(nook.lines().get(i)));
					}
					sign.setText(text.asImmutable(), SignTextSlot.FRONT);
					sign.setWaxed(true);
				}
			} else if (level.getBlockEntity(at) instanceof Container box && level.getBlockState(at).getValue(BarrelBlock.FACING) == Direction.UP) {
				SiteLoot.fill(box, nook.kind(), nook.kind(), level.getRandom());
				level.setBlock(at, level.getBlockState(at).setValue(BarrelBlock.FACING, Direction.DOWN), Block.UPDATE_CLIENTS);
			}
		}
	}

	/** Keeps the cold in or out of whoever is on the mountain. A fire, a castle, a roof of the road and a hot tankard all help. Called every tick, or it would thaw between. */
	static void cold(ServerPlayer player, CrossingLand l, boolean rides, long time) {
		if (player.isCreative() || player.isSpectator() || !player.canFreeze()) {
			return;
		}
		int now = player.getTicksFrozen();
		boolean warm = rides || WARM.getOrDefault(player.getUUID(), 0L) > time || l.works.sheltered(player.getX() - l.x, player.getY(), player.getZ() - l.z)
			|| time % 10 != 0 && now == 0 || player.level().getBrightness(net.minecraft.world.level.LightLayer.BLOCK, player.blockPosition()) > 11;
		if (warm || player.isInPowderSnow) {
			return;
		}
		int most = player.getY() > 110 ? 112 : player.getY() > -20 ? 78 : 40;
		if (now < most) {
			// The game takes two off again every tick.
			player.setTicksFrozen(Math.min(most, now + 2 + (time % 16 == 0 ? 1 : 0)));
		}
	}

	// small wrong things

	private static void wrong(ServerPlayer player, ServerLevel level, CrossingLand l) {
		Procession column = Procession.of(level);
		if (column == null || level.getRandom().nextInt(90) != 0) {
			return;
		}
		Vec3 at = player.position();
		boolean near = column.now(column.nearest(at)).at().distanceTo(at) < 130;
		switch (level.getRandom().nextInt(3)) {
			case 0 -> {
				if (near) {
					// For one second the whole column shows whoever looks the edge of the board.
					column.sideOn();
					Acts.sound(level, at.add(0, 6, 0), "block.wood.step", 2, 0.5);
				}
			}
			case 1 -> {
				if (near) {
					halt(level, column, player, l);
				}
			}
			default -> footprint(player, level, l);
		}
	}

	/** They all stop, and out of the sky comes the creak of a sign that swings on its bracket, from where the empty bracket is if that is not too far. Then they go on. */
	private static void halt(ServerLevel level, Procession column, ServerPlayer player, CrossingLand l) {
		column.stop(170);
		Vec3 arm = Vec3.atCenterOf(CrossingWorks.ARM).add(l.x, 0, l.z);
		for (int i = 0; i < 5; i++) {
			int swing = i;
			Tasks.later(40 + i * 24, () -> {
				if (player.level() == level) {
					Vec3 way = arm.subtract(player.position());
					Vec3 from = player.position().add(way.length() > 420 ? new Vec3(swing % 2 == 0 ? 6 : -6, 26, 0) : way.length() > 26 ? way.normalize().scale(26) : way);
					Acts.sound(level, from, "block.fence_gate.open", 3, swing % 2 == 0 ? 0.5 : 0.62);
					Acts.sound(level, from, "block.chain.step", 3, 0.5);
				}
			});
		}
	}

	/** One bare foot, in snow nobody else has walked on yet. */
	private static void footprint(ServerPlayer player, ServerLevel level, CrossingLand l) {
		CrossingRoad.Spot spot = CrossingRoad.near(player.getX() - l.x, player.getZ() - l.z, 11);
		if (spot == null || spot.s() < 20 || Math.abs(player.getY() - spot.y()) > 3 || spot.s() > CrossingRoad.LONG - 40) {
			return;
		}
		double s = spot.s() + 9 + level.getRandom().nextInt(6), v = Math.clamp(spot.v() + level.getRandom().nextDouble() * 3 - 1.5, -9.5, 9.5);
		Vec3 at = CrossingRoad.at(s, v).add(l.x, 0, l.z);
		Scene scene = Scene.at(level, at).budget(SceneVfx.Kind.COSMETIC, 1);
		scene.add(Displays.skyLit(Displays.item(ProcessionSight.stack("footprint", 0xFFFFFF), Xf.at(0, 0.14, 0).rotate(new Quaternionf().rotationY((float) -CrossingRoad.heading(s))).scale(0.75f))));
		scene.lifetime(20 * 90).start();
		Acts.sound(level, at, "block.snow.step", 0.8, 0.7);
	}

	// content

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		if (!hooked) {
			hooked = true;
			Procession.hook();
			SnowSlides.hook();
			FeatherHole.hook();
			HideTusks.hook();
			ServerLifecycleEvents.SERVER_STARTED.register(server -> {
				STRIDES.clear();
				Tasks.every(20, Crossing::count);
			});
			ServerLifecycleEvents.SERVER_STOPPED.register(server -> {
				Procession.forget();
				SnowSlides.forget();
				FeatherHole.forget();
			});
			DamageEvents.BEFORE_HIT.register(strike -> {
				if (strike.victim() instanceof ServerPlayer player && painted(player)) {
					strike.multiply(0);
				} else if (strike.attacker() instanceof ServerPlayer player && painted(player)) {
					strike.multiply(0);
				}
			});
		}
		kit.block("crossing_granite", "Pass Granite", 1.8, 0, "Grey and hard and there is a great deal of it. Somebody cut a road into this with a hammer. It must have been a long week.");
		kit.block("crossing_slate", "Black Slate", 1.6, 0, "It splits along one slant and no other. The road goes along that slant wherever it can.");
		kit.block("crossing_gneiss", "Folded Stone", 1.8, 0, "Bands that were level once. Something leaned on them for a very long time and then lost interest.");
		kit.block("crossing_rime", "Rimed Rock", 1.6, 0, "One night of frost on it. Every feather of it points at where the wind is coming from, and so will you.");
		kit.block("crossing_firn", "Old Snow", 0.6, 0, "The snow of other years, each on top of the last. There is a line where every summer was. The lines are very thin.");
		kit.block("crossing_trod", "Trodden Snow", 0.8, 0, "Thirty seven have gone over it, a good many times. In the evenings it is as hard as a floor.");
		kit.block("crossing_board", "Painted Board", 1.2, 0, "Blue over white over wood, and all three have been too near a fire. Press on a blister and it goes in. Later it comes out again.");
		kit.ore("crossing_blister_tin", "Blister Tin", 0, -60, 140, 0, Items.RAW_IRON, "Tin that came up in bubbles and set that way. Each has a skin like paint. Some of them have paint.");
		kit.ore("crossing_cliffcopper", "Cliffcopper", 1, -50, 220, 0, Items.RAW_COPPER, "It only grows over a drop. The best of it is always one arm further out than you have arms.");
		kit.ore("crossing_highpass_silver", "Highpass Silver", 2, 40, 300, 0, Items.RAW_IRON, "Blue while it is up here and white once it has been carried down. It would rather be blue.");
		kit.ore("crossing_tuskstone", "Tuskstone", 3, 110, 316, 0, Items.RAW_GOLD, "Stone with the grain of ivory in it, and it curves. They come in pairs. The other one is on the far side of the mountain.");
		kit.part("crossing_bell_tongue", "Tongue of the Bell", Items.IRON_INGOT, "It hung in the tower on the back of the Painted Bull and said the same thing for a very long time. One side of it is worn flat with saying it.");

		armour(kit, act);
		weapons(kit, act);

		kit.tool(ItemKind.PICKAXE, "crossing_ledge_pick", "Ledge Pick", "For cutting steps in ice. There are four hundred and twelve notches in the handle, and then there is room for more.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "crossing_stake_axe", "Stake Axe", "For the stakes along the edge. One end of it drives them in. The other end is for whoever has been pulling them out.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "crossing_slide_shovel", "Slide Shovel", "Wide in the blade and long in the handle. It is for finding people. The inn keeps a list of who it has found.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "crossing_bale_hook", "Bale Hook", "For moving hay. There are bales up here as big as houses and nobody has ever seen one of them eat.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "crossing_ice_line", "Ice Line", "A short rod for a hole in the lake. What lives down there has only ever seen the undersides of boots.", null, INTELLIGENCE, 20);

		kit.charm("crossing_harness_bell", "Harness Bell", Items.GOLD_NUGGET, "One of the small ones from the harness. It rings with every step. The big one in the tower answers, a little late.",
			"It rings while you keep moving. Every five seconds without a stop are worth 20 Strength and 6 Speed, up to three times that. Stand still for two seconds and it has to start again.", player -> {
				int runs = runs(player) / 5;
				if (runs > 0) {
					act.buff(player, "crossing_harness_bell", 1.5, STRENGTH, 20 * Math.min(3, runs), SPEED, 6 * Math.min(3, runs));
				}
			}, STRENGTH, 12, SPEED, 6);
		kit.charm("crossing_blister", "Blister of Paint", Items.PAPER, "A flake of grey as big as a hand, with some pink in it. It came up in a fire in another copy and it is still warm.",
			"When you lose a quarter of your health within a second a blister comes up. For six seconds you have 170 more Defense. It takes half a minute to dry.", player -> {
				double was = HEALTHY.getOrDefault(player.getUUID(), Vitals.hp(player)), is = Vitals.hp(player);
				long time = player.level().getGameTime();
				HEALTHY.put(player.getUUID(), is);
				if (was - is > Vitals.maxHp(player) * 0.25 && time > BLISTER.getOrDefault(player.getUUID(), 0L)) {
					BLISTER.put(player.getUUID(), time + 600);
					act.buff(player, "crossing_blister", 6, DEFENSE, 170);
					Acts.sound(player, "block.lava.pop", 1.4, 0.7);
					player.level().sendParticles(new DustParticleOptions(PINK, 1.8f), player.getX(), player.getY(0.6), player.getZ(), 24, 0.4, 0.5, 0.4, 0);
				}
			}, DEFENSE, 15, HEALTH, 30);
		kit.food("crossing_howdah_pie", "Howdah Pie", Items.PUMPKIN_PIE, "Baked for people who eat with one hand and hold on with the other. The crust is meant to be thrown away. Nobody knows.", "Eat",
			"Heals 28% of your health and gives 55 more Defense for 40 seconds.", 40, player -> {
				Acts.heal(player, 0.28);
				act.buff(player, "crossing_howdah_pie", 40, DEFENSE, 55);
			}, "minecraft:wheat", 4);
		kit.food("crossing_hot_tankard", "Hot Tankard", Items.HONEY_BOTTLE, "Ale with a hot iron put into it. The inn sends them down the mountain with whoever is going that way. Nobody is going that way.", "Drink",
			"Heals 12% of your health and gives 50 more Strength for 45 seconds. For four minutes the cold of the pass does nothing to you.", 30, player -> {
				Acts.heal(player, 0.12);
				act.buff(player, "crossing_hot_tankard", 45, STRENGTH, 50);
				WARM.put(player.getUUID(), player.level().getGameTime() + 20 * 240);
				player.setTicksFrozen(0);
			}, "minecraft:wheat", 2, "minecraft:sugar", 1);
		kit.odd("crossing_sample_board", "Painter's Sample", Items.PAPER, "A small board to show a customer. It has an elephant on it, very well done. On the back there is a price. The price is crossed out.",
			Kit.click("Only Painted", 45, 20, "For three seconds you are a picture. Nothing can touch you, and there is nothing you can touch.", Crossing::paint));

		creatures(kit);
		sites(kit);
	}

	private static void armour(Kit kit, Acts act) {
		kit.armour(ARMOUR, "Painted Hide", new String[] {"The Little Keep", "Painted Hide", "Harness Breeches", "Board Boots"}, 0x8E7F88, 1.0,
				"A grey hide with every wrinkle painted on it, worn like a cape over everything else. Two short tusks stand out from the shoulders. The helmet is a tower with a flag on it, and there is a very small window in the back with somebody's washing in it.",
				HEALTH, 40, DEFENSE, 20, STRENGTH, 10)
			.two("Thick Skinned. +55 Defense and +40 Health.", DEFENSE, 55, HEALTH, 40)
			.four("The Edge of the Board. Look straight at the nearest enemy within 16 blocks and there is hardly any of you to hit, which is worth 150 Defense. Stand with your side to it and you are as big as a sign, which is worth 80 Strength.", HEALTH, 60)
			.always(player -> {
				LivingEntity near = Gear.nearestEnemy(player, player.position(), 16);
				if (near == null) {
					return;
				}
				Vec3 to = near.position().subtract(player.position()).multiply(1, 0, 1), look = player.getLookAngle().multiply(1, 0, 1);
				double facing = to.lengthSqr() < 0.01 || look.lengthSqr() < 0.01 ? 1 : Math.abs(to.normalize().dot(look.normalize()));
				if (facing > 0.86) {
					act.buff(player, "crossing_edge", 1.5, DEFENSE, 150);
				} else if (facing < 0.6) {
					act.buff(player, "crossing_side", 1.5, STRENGTH, 80);
				}
			})
			.on(1, Ability.of("Both Tusks", Trigger.ON_HIT, "With the whole set worn and three seconds of running behind you, your next hit goes in with both tusks. It does 250 to everything within three and a half blocks in front of you and throws it over your head.", use -> {
				ServerPlayer player = use.player();
				if (Gear.setForm(player, ARMOUR) <= 0 || runs(player) < 3) {
					return false;
				}
				STRIDES.remove(player.getUUID());
				HideTusks.jab(player);
				toss(player, act, 3.5, 250);
				return true;
			}).cooldown(8)).winged().make();
	}

	/** Everything close in front of somebody goes up on two tusks and comes down behind them. */
	private static void toss(ServerPlayer player, Acts act, double reach, double damage) {
		ServerLevel level = player.level();
		Vec3 look = player.getLookAngle().multiply(1, 0, 1), way = look.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : look.normalize();
		for (LivingEntity each : Gear.nearby(level, player.position().add(way.scale(reach * 0.6)), reach, Gear.enemies(player))) {
			act.strike(player, each, damage);
			if (!Gear.resistsControl(each)) {
				each.setDeltaMovement(way.scale(-0.55).add(0, 0.85, 0));
				each.needsSync = true;
			}
		}
		Acts.sound(level, player.position(), "entity.ravager.attack", 1.4, 0.7);
		Acts.sound(level, player.position(), "block.wood.hit", 1.4, 0.6);
		Gear.slash(player, GREY, reach + 0.6, 120);
	}

	private static void weapons(Kit kit, Acts act) {
		kit.gear("crossing_tower_bell", "The Bell in the Tower", ItemKind.MACE, true, "It was cast for a tower and has been hung on a pole. The first stroke tells everybody that you are here. The second is the mountain saying that it knows.",
			List.of(Kit.click("Twice for Everybody", 60, 9, "It rings. Everything within nine blocks takes 250 and is slowed. A second and a half later the echo comes back in from there for 230 and brings them along.", player -> toll(player, act))),
			DAMAGE, 215, STRENGTH, 90, CRIT_CHANCE, 20, CRIT_DAMAGE, 65);
		kit.gear("crossing_long_tusk", "The Long Tusk", ItemKind.SWORD, false, "It has been sharpened by somebody who thought a tusk was a sword that had not been finished. There is a band of gold round it with a number, and the number is 38.",
			List.of(Kit.click("Head Down", 55, 9, "You put your head down and run nine blocks. Whatever is in the way takes 290 and goes over your shoulder.", player -> run(player, act))),
			DAMAGE, 200, STRENGTH, 85, CRIT_DAMAGE, 50);
		kit.gear("crossing_goad", "The Goad", ItemKind.SPEAR, false, "A hook and a point on a long pole, for telling something forty blocks high where to go. It takes it as a suggestion.",
			List.of(Kit.click("Walk On", 60, 10, "One of them walks out of you and on for sixteen blocks, no higher than a house. Everything it steps on takes 310 and is put aside.", player -> walk(player, act))),
			DAMAGE, 195, STRENGTH, 95, CRIT_CHANCE, 15, DEFENSE, 15);
		kit.gear("crossing_howdah_bow", "Howdah Bow", ItemKind.BOW, false, "Two short tusks and a string of harness. It is made to be shot downwards from a great height. From down here it does what it can.",
			List.of(Kit.swing("From the Castle", 50, 7, "Where you look, within 32 blocks, twelve arrows come down from somewhere above over one second. Each does 62 to whatever stands within two blocks of where it lands.", player -> volley(player, act))),
			DAMAGE, 200, STRENGTH, 90, CRIT_CHANCE, 15, CRIT_DAMAGE, 55);
		kit.gear("crossing_switchback_staff", "Switchback Staff", ItemKind.STAFF, false, "A walking stick with a brass badge on it for every turning. Point it at the top and it goes there. It takes its time about it.",
			List.of(Kit.click("Switchback", 60, 7, "Snow comes down the slope in front of you in four turns, from one side to the other and back. Each turn does 165 to what it crosses, and most of them cross everything.", player -> switchback(player, act))),
			DAMAGE, 84, INTELLIGENCE, 224);
	}

	private static void toll(ServerPlayer player, Acts act) {
		ServerLevel level = player.level();
		Scene scene = Scene.on(player).budget(SceneVfx.Kind.COSMETIC, 1);
		var bell = scene.add(Displays.skyLit(Displays.item(ProcessionSight.stack("bell", 0xFFFFFF), Xf.at(0, 3.4, 0).scale(0.001f))));
		scene.at(1, () -> scene.tween(bell, Xf.at(0, 3.4, 0).rotZ(24).scale(1.6f), 3));
		for (int i = 0; i < 6; i++) {
			int side = i % 2 == 0 ? -1 : 1;
			float swing = 24f * side * (1 - i / 7f);
			scene.at(5 + i * 6, () -> scene.tween(bell, Xf.at(0, 3.4, 0).rotZ(swing).scale(1.6f), 6));
		}
		scene.lifetime(42).start();
		Vec3 at = player.position();
		ring(level, at, 9, false);
		Acts.sound(level, at, "block.bell.use", 3, 0.6);
		for (LivingEntity each : Gear.nearby(level, at, 9, Gear.enemies(player))) {
			act.strike(player, each, 250);
			Gear.slow(each, 45, 50);
		}
		Tasks.later(30, () -> {
			if (!player.isAlive() || player.level() != level) {
				return;
			}
			Vec3 here = player.position();
			ring(level, here, 9, true);
			Acts.sound(level, here, "block.bell.resonate", 3, 0.7);
			for (LivingEntity each : Gear.nearby(level, here, 10, Gear.enemies(player))) {
				act.strike(player, each, 230);
				if (!Gear.resistsControl(each)) {
					each.setDeltaMovement(here.subtract(each.position()).multiply(0.22, 0, 0.22).add(0, 0.25, 0));
					each.needsSync = true;
				}
			}
		});
	}

	/** Circles of snow that jump up one after the other, from the middle outwards or from the outside in. */
	private static void ring(ServerLevel level, Vec3 at, double radius, boolean inwards) {
		for (int i = 1; i <= 6; i++) {
			double r = radius * (inwards ? 7 - i : i) / 6.0;
			Tasks.later(i * 2, () -> Sfx.circle(level, at.add(0, 0.25, 0), r, new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SNOW_BLOCK.defaultBlockState()), (int) (10 + r * 7)));
		}
	}

	private static void run(ServerPlayer player, Acts act) {
		ServerLevel level = player.level();
		Vec3 look = player.getLookAngle().multiply(1, 0, 1), way = look.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : look.normalize();
		Set<LivingEntity> met = new HashSet<>();
		for (int i = 0; i < 11; i++) {
			int step = i;
			Tasks.later(1 + i, () -> {
				if (!player.isAlive() || player.level() != level) {
					return;
				}
				double speed = 0.95 * Math.min(1, (12 - step) / 6.0);
				player.setDeltaMovement(way.x * speed, Math.min(0.1, player.getDeltaMovement().y), way.z * speed);
				player.connection.send(new ClientboundSetEntityMotionPacket(player));
				level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SNOW_BLOCK.defaultBlockState()), player.getX(), player.getY() + 0.2, player.getZ(), 6, 0.3, 0.1, 0.3, 0.1);
				for (LivingEntity each : Gear.nearby(level, player.position().add(way.scale(1.2)), 2.3, Gear.enemies(player))) {
					if (met.add(each)) {
						act.strike(player, each, 290);
						Acts.sound(level, each.position(), "entity.ravager.attack", 1.2, 0.8);
						if (!Gear.resistsControl(each)) {
							each.setDeltaMovement(way.scale(-0.35).add(-way.z * 0.2, 0.8, way.x * 0.2));
							each.needsSync = true;
						}
					}
				}
			});
		}
		Acts.sound(level, player.position(), "entity.ravager.roar", 0.8, 1.3);
	}

	/** An elephant at a fraction of his size walks from somebody to a place and steps on what is in between. */
	private static void walk(ServerPlayer player, Acts act) {
		ServerLevel level = player.level();
		Vec3 look = player.getLookAngle().multiply(1, 0, 1), way = look.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : look.normalize(), from = player.position().add(0, 0.05, 0);
		double heading = Math.atan2(way.z, way.x), size = 0.2, far = 16;
		int ticks = 40;
		Scene scene = Scene.at(level, from).budget(SceneVfx.Kind.COSMETIC, 5);
		DisplayElement[] parts = new DisplayElement[5];
		for (int i = 0; i < 5; i++) {
			parts[i] = scene.add(Displays.skyLit(Displays.item(ProcessionSight.stack(i == 0 ? "mid_body" : i % 2 == 1 ? "mid_leg_hind" : "mid_leg_fore", RED), Xf.identity().scale(0.001f))));
		}
		Set<LivingEntity> met = new HashSet<>();
		scene.every(1, () -> {
			double t = Math.min(1, scene.age() / (double) ticks), s = far * t, much = Math.min(1, Math.min(scene.age() / 5.0, (ticks + 6 - scene.age()) / 6.0));
			if (scene.age() % 2 == 1) {
				stands(scene, parts, way.scale(s), heading, s / size / Elephant.STRIDE, size * Math.max(0.02, much), 2);
			}
			Vec3 at = from.add(way.scale(s));
			for (LivingEntity each : Gear.nearby(level, at, 3.4, Gear.enemies(player))) {
				Vec3 off = each.position().subtract(at);
				double aside = off.z * way.x - off.x * way.z;
				if (Math.abs(aside) < 2.4 && met.add(each)) {
					act.strike(player, each, 310);
					Acts.sound(level, each.position(), "entity.ravager.step", 1.6, 0.6);
					if (!Gear.resistsControl(each)) {
						double side = aside >= 0 ? 1 : -1;
						each.setDeltaMovement(new Vec3(-way.z * side, 0, way.x * side).scale(0.6).add(0, 0.35, 0));
						each.needsSync = true;
					}
				}
			}
			if (scene.age() % 5 == 0) {
				Acts.sound(level, at, "entity.ravager.step", 1.0, 0.7);
				level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SNOW_BLOCK.defaultBlockState()), at.x, at.y + 0.2, at.z, 14, 1.2, 0.1, 1.2, 0.1);
			}
			if (scene.age() % 10 == 3) {
				Acts.sound(level, at, "block.note_block.bell", 0.7, 0.9);
			}
		});
		scene.lifetime(ticks + 8).start();
	}

	/** Puts the five parts of a small elephant where they belong after so many steps. */
	static void stands(Scene scene, DisplayElement[] parts, Vec3 at, double heading, double steps, double size, int ticks) {
		Quaternionf way = Elephant.stands(heading, 0);
		Vec3 middle = at.add(Elephant.place(heading, 0, 0, 41 * size, 0));
		scene.tween(parts[0], Xf.at(middle).rotate(way).scale((float) (32 * size)), ticks);
		double[][] feet = Elephant.feet(steps);
		for (int leg = 0; leg < 4; leg++) {
			double hip = leg % 2 == 0 ? -10.6 : 8.4;
			Vec3 top = at.add(Elephant.place(heading, 0, hip * size, 20.1 * size, feet[leg][1] * size));
			scene.tween(parts[1 + leg], Xf.at(top).rotate(new Quaternionf(way).rotateZ((float) Math.atan2(feet[leg][0] - hip, 20))).scale((float) (32 * size)), ticks);
		}
	}

	private static void volley(ServerPlayer player, Acts act) {
		ServerLevel level = player.level();
		Vec3 at = Acts.aim(player, 32);
		Scene scene = Scene.at(level, at).budget(SceneVfx.Kind.COSMETIC, 12);
		Acts.sound(level, player.position(), "entity.arrow.shoot", 1.4, 0.6);
		for (int i = 0; i < 12; i++) {
			double turn = i * 2.399963, out = 0.9 * Math.sqrt(i);
			Vec3 spot = new Vec3(Math.cos(turn) * out, 0, Math.sin(turn) * out), high = spot.add(5, 17, 3), fall = spot.subtract(high);
			int lands = 12 + i * 5 / 3;
			var arrow = scene.add(Displays.item(new net.minecraft.world.item.ItemStack(Items.ARROW), Xf.at(high).scale(0.001f)));
			scene.at(lands - 6, () -> scene.tween(arrow, Xf.at(high).aim(fall.x, fall.y, fall.z).rotX(90).rotZ(-45).scale(1.6f), 1));
			scene.at(lands - 4, () -> scene.tween(arrow, Xf.at(spot.add(0, 0.5, 0)).aim(fall.x, fall.y, fall.z).rotX(90).rotZ(-45).scale(1.6f), 4));
			scene.at(lands, () -> {
				Vec3 hit = at.add(spot);
				Gear.nearby(level, hit, 2, Gear.enemies(player)).forEach(each -> act.strike(player, each, 62));
				Acts.sound(level, hit, "entity.arrow.hit", 1, 0.9);
				level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SNOW_BLOCK.defaultBlockState()), hit.x, hit.y + 0.2, hit.z, 6, 0.3, 0.1, 0.3, 0.05);
			});
		}
		scene.lifetime(60).start();
	}

	private static void switchback(ServerPlayer player, Acts act) {
		ServerLevel level = player.level();
		Vec3 look = player.getLookAngle().multiply(1, 0, 1), way = look.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : look.normalize(), side = new Vec3(-way.z, 0, way.x), at = player.position();
		Vec3 last = at.add(way.scale(19)).add(side.scale(-6));
		for (int i = 0; i < 4; i++) {
			// It comes towards whoever called it.
			Vec3 a = last, b = at.add(way.scale(15 - i * 4.4)).add(side.scale(i % 2 == 0 ? 6 : -6));
			Tasks.later(4 + i * 7, () -> {
				if (!player.isAlive()) {
					return;
				}
				for (int k = 0; k <= 12; k++) {
					Vec3 p = a.lerp(b, k / 12.0);
					level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SNOW_BLOCK.defaultBlockState()), p.x, p.y + 0.4, p.z, 9, 0.5, 0.35, 0.5, 0.12);
					level.sendParticles(ParticleTypes.CLOUD, p.x, p.y + 0.5, p.z, 1, 0.4, 0.2, 0.4, 0.02);
				}
				Acts.sound(level, b, "block.powder_snow.break", 2, 0.6);
				Acts.sound(level, b, "entity.breeze.slide", 1, 0.7);
				Gear.along(player, a, b, 2.6).forEach(each -> {
					act.strike(player, each, 165);
					if (!Gear.resistsControl(each)) {
						each.setDeltaMovement(b.subtract(a).normalize().scale(0.45).add(0, 0.18, 0));
						each.needsSync = true;
					}
				});
			});
			last = b;
		}
	}

	/** Whether somebody is only a picture at the moment. */
	static boolean painted(ServerPlayer player) {
		return PAINTED.getOrDefault(player.getUUID(), 0L) > player.level().getGameTime();
	}

	private static void paint(ServerPlayer player) {
		PAINTED.put(player.getUUID(), player.level().getGameTime() + 60);
		Acts.effect(player, MobEffects.INVISIBILITY, 3, 1);
		Scene scene = Scene.on(player).budget(SceneVfx.Kind.COSMETIC, 1);
		// A board with an elephant on it, as high as a person. It turns slowly, so everybody sees the edge of it once.
		var board = scene.add(Displays.skyLit(Displays.item(ProcessionSight.stack("far", RED), Xf.at(0, 1.37, 0).scale(0.001f))));
		scene.every(4, () -> scene.tween(board, Xf.at(0, 1.37, 0).rotY(scene.age() * 3f).scale(1.07f), 4));
		scene.lifetime(60).start();
		Acts.sound(player, "block.wood.place", 1.6, 0.6);
		Acts.sound(player, "item.brush.brushing.generic", 1.6, 0.8);
		Tasks.later(60, () -> {
			if (player.isAlive()) {
				Acts.sound(player, "block.wood.break", 1.4, 0.7);
			}
		});
	}

	/** For how many seconds somebody has kept moving. */
	private static int runs(ServerPlayer player) {
		Stride stride = STRIDES.get(player.getUUID());
		return stride == null ? 0 : stride.runs;
	}

	/** Once a second for everybody, wherever they are: the bell and the hide are worn in other places as well. */
	private static void count() {
		for (ServerPlayer player : Tasks.server().getPlayerList().getPlayers()) {
			Stride stride = STRIDES.computeIfAbsent(player.getUUID(), id -> new Stride());
			boolean moved = stride.at.subtract(player.position()).horizontalDistanceSqr() > 2.4 * 2.4;
			stride.at = player.position();
			stride.still = moved ? 0 : stride.still + 1;
			stride.runs = moved ? stride.runs + 1 : stride.still > 1 ? 0 : stride.runs;
		}
	}

	// who is about

	private void creatures(Kit kit) {
		hand = kit.creature(MobType.define("crossing_stable_hand", EntityTypes.ZOMBIE).name("Stable Hand").hp(32).speed(0.92).every(90, mob -> {
			// He has a fork as long as a room, and he puts down straw with it wherever you are.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 4 && player.distanceToSqr(mob) < 150) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 from = mob.position(), to = from.add(player.position().subtract(from).multiply(1, 0, 1).normalize().scale(9));
				Telegraph.line(level, from, to, 1.7, 24, GOLD).onFire(() -> {
					if (!mob.isAlive()) {
						return;
					}
					Sfx.line(level, from.add(0, 0.9, 0), to.add(0, 0.6, 0), new BlockParticleOption(ParticleTypes.BLOCK, Blocks.HAY_BLOCK.defaultBlockState()), 0.35);
					Acts.sound(level, from, "entity.player.attack.sweep", 1.4, 0.6);
					if (player.isAlive() && player.level() == level && GreatPyramid.near(from, to, player.position()) <= 1.3) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0.6));
					}
				});
				Acts.sound(mob, "block.grass.break", 1.4, 0.7);
			}
		}), Look.suit("crossing_stable_hand").withHead());
		dog = kit.creature(MobType.define("crossing_barrel_dog", EntityTypes.WOLF).name("Barrel Dog").hp(26).speed(1.05).scale(1.35).hunts().every(110, mob -> {
			// It has found you, and it is so pleased about it that it knocks you over.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 9 && player.distanceToSqr(mob) < 170) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 at = player.position();
				Telegraph.circle(level, at, 2.4, 24, 0xC98A4A).onFire(() -> {
					if (!mob.isAlive()) {
						return;
					}
					Vec3 jump = at.subtract(mob.position());
					mob.setDeltaMovement(jump.x * 0.12, 0.42, jump.z * 0.12);
					mob.needsSync = true;
					Acts.sound(mob, "entity.wolf.growl", 1.4, 0.7);
					Tasks.later(9, () -> {
						Acts.sound(level, at, "block.snow.fall", 2, 0.6);
						level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SNOW_BLOCK.defaultBlockState()), at.x, at.y + 0.2, at.z, 40, 1.2, 0.2, 1.2, 0.12);
						if (mob.isAlive() && player.isAlive() && player.level() == level && player.position().distanceTo(at) < 2.6) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0.4));
							Acts.effect(player, MobEffects.SLOWNESS, 2, 3);
						}
					});
				});
				Acts.sound(mob, "entity.wolf.pant", 1.6, 0.7);
			}
		}), Look.wolf("crossing_barrel_dog").withShell("crossing_barrel"));
		drift = kit.creature(MobType.define("crossing_snowdrift", EntityTypes.SPIDER).name("Snowdrift").hp(28).speed(0.72).every(100, mob -> {
			// It was lying against the rock like all the others. It falls on the ground round it and the ground passes that on.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 60) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 at = mob.position();
				Telegraph.ring(level, at, 1.6, 5.2, 26, SNOW).onFire(() -> {
					if (!mob.isAlive()) {
						return;
					}
					Sfx.circle(level, at.add(0, 0.4, 0), 3.4, new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SNOW_BLOCK.defaultBlockState()), 70);
					Acts.sound(level, at, "block.powder_snow.break", 2, 0.5);
					double far = player.position().distanceTo(at);
					if (player.isAlive() && player.level() == level && far > 1.4 && far < 5.4) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0.8));
						player.setTicksFrozen(Math.min(138, player.getTicksFrozen() + 60));
					}
				});
				Acts.sound(mob, "block.powder_snow.step", 1.8, 0.5);
			}
		}), Look.shell("crossing_snowdrift"));
		ostler = kit.creature(MobType.define("crossing_ostler", EntityTypes.VINDICATOR).name("The Ostler").hp(52).speed(1.0).scale(1.3).every(80, mob -> {
			// He has stabling for thirty eight and counts thirty seven, and then he sees you. The noose goes round you and the pole comes down where it holds you.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 330) {
				noose(mob, player);
			}
		}), Look.suit("crossing_ostler").withHead());
		local(hand, 6);
		local(dog, 4);
		local(drift, 4);
		hunter(ostler);
		body = kit.creature(CopyBoss.body("crossing_painted_bull", "The Painted Bull", EntityTypes.ZOMBIE, 9).speed(0.0), null);
	}

	private static void noose(Mob mob, ServerPlayer player) {
		ServerLevel level = (ServerLevel) mob.level();
		Vec3 at = player.position();
		Telegraph.circle(level, at, 3, 22, 0x8A5A32).onFire(() -> {
			if (!mob.isAlive()) {
				return;
			}
			Sfx.circle(level, at.add(0, 0.5, 0), 3, new DustParticleOptions(0xB98A54, 1.4f), 40);
			Acts.sound(level, at, "item.lead.tied", 1.8, 0.6);
			if (!player.isAlive() || player.level() != level || player.position().distanceTo(at) > 3.2) {
				return;
			}
			Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.04).knockback(0));
			Vec3 pull = mob.position().subtract(player.position()).multiply(1, 0, 1);
			player.setDeltaMovement(pull.normalize().scale(Math.min(1.2, pull.length() * 0.15)).add(0, 0.25, 0));
			player.connection.send(new ClientboundSetEntityMotionPacket(player));
			Tasks.later(14, () -> {
				if (!mob.isAlive() || !player.isAlive() || player.level() != level) {
					return;
				}
				Vec3 way = player.position().subtract(mob.position()).multiply(1, 0, 1), from = mob.position(), to = from.add(way.lengthSqr() < 0.01 ? new Vec3(1, 0, 0) : way.normalize().scale(7));
				Telegraph.line(level, from, to, 2, 18, RED).onFire(() -> {
					Acts.sound(level, to, "block.wood.break", 1.8, 0.5);
					Sfx.line(level, from.add(0, 0.3, 0), to.add(0, 0.3, 0), new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SNOW_BLOCK.defaultBlockState()), 0.3);
					if (mob.isAlive() && player.isAlive() && player.level() == level && GreatPyramid.near(from, to, player.position()) <= 1.4) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.10).knockback(0.5));
					}
				});
			});
		});
		Acts.sound(mob, "item.armor.equip_leather", 1.6, 0.5);
	}

	private void sites(Kit kit) {
		site("crossing_lengthsman", "The Lengthsman's House", 3, "crossing_stable_hand", "crossing_barrel_dog", "crossing_barrel_dog");
		site("crossing_far_sledge", "The Far Sledge", 3, "crossing_snowdrift", "crossing_snowdrift", "crossing_barrel_dog");
		site("crossing_ice_works", "The Ice Works", 3, "crossing_stable_hand", "crossing_snowdrift");
		site("crossing_cold_chapel", "The Bell House", 2, "crossing_stable_hand", "crossing_stable_hand");
		kit.loot("crossing_castle", Loot.drop("crossing_howdah_pie", 1, 3, 0.6), Loot.drop("crossing_hot_tankard", 1, 2, 0.5), Loot.drop("minecraft:arrow", 4, 16, 0.6), Loot.drop("minecraft:gold_ingot", 1, 5, 0.4), Loot.drop("minecraft:wheat", 4, 14, 0.6),
			Loot.rare("crossing_harness_bell", 0.02), Loot.rare("crossing_blister", 0.02));
		kit.loot("crossing_shed", Loot.drop("crossing_hot_tankard", 1, 2, 0.6), Loot.drop("minecraft:charcoal", 2, 8, 0.7), Loot.drop("minecraft:spruce_log", 2, 6, 0.5), Loot.drop("minecraft:lantern", 1, 1, 0.3));
		kit.loot("crossing_hollow", Loot.drop("raw_crossing_highpass_silver", 3, 8, 0.9), Loot.drop("raw_crossing_tuskstone", 1, 4, 0.7), Loot.drop("crossing_howdah_pie", 1, 2, 0.4), Loot.rare("crossing_harness_bell", 0.03), Loot.rare("crossing_blister", 0.03));
		kit.loot("crossing_lengthsman", Loot.drop("crossing_hot_tankard", 1, 3, 0.7), Loot.drop("minecraft:charcoal", 4, 12, 0.7), Loot.drop("minecraft:string", 2, 8, 0.5), Loot.rare("crossing_harness_bell", 0.02));
		kit.loot("crossing_far_sledge", Loot.drop("crossing_howdah_pie", 1, 4, 0.7), Loot.drop("minecraft:leather", 2, 8, 0.6), Loot.drop("minecraft:iron_ingot", 2, 9, 0.5), Loot.rare("crossing_blister", 0.02));
		kit.loot("crossing_ice_works", Loot.drop("minecraft:packed_ice", 4, 16, 0.8), Loot.drop("minecraft:cod", 2, 9, 0.5), Loot.drop("minecraft:wheat", 4, 12, 0.6), Loot.rare("crossing_blister", 0.02));
		kit.loot("crossing_cold_chapel", Loot.drop("minecraft:gold_ingot", 2, 7, 0.6), Loot.drop("minecraft:candle", 2, 8, 0.7), Loot.drop("crossing_hot_tankard", 1, 2, 0.4), Loot.rare("crossing_harness_bell", 0.03));
		kit.loot("crossing_bull_ring", Loot.drop("minecraft:gold_ingot", 4, 12, 0.7), Loot.drop("crossing_howdah_pie", 2, 4, 0.8), Loot.drop("crossing_hot_tankard", 2, 4, 0.8));
		kit.loot("crossing_inn", Loot.drop("crossing_howdah_pie", 2, 5, 0.9), Loot.drop("crossing_hot_tankard", 2, 5, 0.9), Loot.drop("minecraft:gold_ingot", 3, 9, 0.7), Loot.drop("crossing_sample_board", 1, 1, 0.4), Loot.rare("crossing_blister", 0.05));
		kit.loot("crossing_camp", Loot.drop("crossing_howdah_pie", 2, 5, 0.8), Loot.drop("crossing_hot_tankard", 1, 4, 0.8), Loot.drop("minecraft:paper", 2, 8, 0.6), Loot.drop("minecraft:lantern", 1, 3, 0.5));
		kit.loot("crossing_halt", Loot.drop("minecraft:wheat", 6, 20, 0.8), Loot.drop("minecraft:apple", 2, 8, 0.6), Loot.drop("minecraft:gold_nugget", 3, 14, 0.6), Loot.drop("minecraft:leather", 1, 6, 0.4), Loot.rare("crossing_harness_bell", 0.03));
	}

	@Override
	public @Nullable CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new PaintedBull(this, body, hand, level, centre, participants);
	}
}
