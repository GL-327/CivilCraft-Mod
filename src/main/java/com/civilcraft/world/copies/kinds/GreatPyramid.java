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
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Telegraph;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import com.civilcraft.world.copies.Kit;
import com.civilcraft.world.copies.Letter;
import com.civilcraft.world.copies.Masonry;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.piece.HaulWay;
import com.civilcraft.world.copies.piece.Pyramid;
import com.civilcraft.world.copies.piece.PyramidInside;
import com.civilcraft.world.copies.piece.PyramidLand;
import com.civilcraft.world.copies.piece.PyramidTop;
import com.civilcraft.world.copies.piece.SetPiece;
import com.civilcraft.world.copies.piece.WorkTown;
import com.civilcraft.world.structure.SiteLoot;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.Filterable;
import net.minecraft.world.Container;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.WrittenBookContent;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LecternBlock;
import net.minecraft.world.level.block.entity.LecternBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Copy F11, The Great Pyramid. Subject: one builder's level, A-frame and plumb bob, left in a pit of E-11 with its line still swinging. The
 * void made the one place such a thing would be needed: a pyramid a thousand blocks along each side, half built, with every oven round it
 * cold and every door open. The one thing only this copy does is where down is. A bob as big as a house hangs over it all from the top of
 * the sky, and down is wherever that is. {@link PlumbLine} swings it and {@link Courses} keeps what people have built.
 */
public final class GreatPyramid extends Copy {
	static final String ARMOUR = "pyramid_cased";
	private static final String[] PARTS = {"white_desert", "great_works", "river_strip", "stone_cliffs", "work_streets"};
	private static final int RED = 0xB23A26, BRONZE = 0xC9913F, SAND = 0xF1E8D4;
	/** The land that was made last. */
	private static volatile @Nullable PyramidLand land;
	private static boolean hooked;
	private static MobType hauler;
	private static MobType roller;
	private static MobType body;
	private static volatile List<Nook> nooks = List.of();
	private static @Nullable PyramidLand nooksOf;
	/** Until when somebody falls the way they look, and how many lines of red paint somebody has on them. */
	private static final Map<UUID, Long> FALLS = new HashMap<>();
	private static final Map<UUID, Painted> PAINTED = new HashMap<>();

	private static final class Painted {
		int lines, clean;
	}

	public GreatPyramid() {
		super(Letter.F, 11, "The Great Pyramid", 0xE8C468);
	}

	@Override
	public String subject() {
		return "one builder's level, A-frame and plumb bob, left in a pit of E-11, line still swinging";
	}

	@Override
	public String arrival() {
		return "Reading: hot. Cut stone, old rope and a floor that is not quite sure of itself.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:pyramid_chalk", "minecraft:calcite");
	}

	@Override
	public String bossPlace() {
		return "pyramid_setting_floor";
	}

	/** It hangs over one place only, and that is the one the bob comes down to. */
	@Override
	public int bossRooms() {
		return 0;
	}

	@Override
	public List<Stand> bossStands() {
		PyramidLand l = land;
		return l == null ? List.of() : List.of(new Stand(bossPlace(), l.x, l.z + PyramidTop.FLOOR_B, 0));
	}

	@Override
	public Land land(long seed, Ground original) {
		int[] at = SetPiece.spot(seed, 14, 60, 400);
		PyramidLand made = new PyramidLand(seed, at[0], at[1], new Pyramid.Palette(Blk.of("cc:pyramid_sand"), Blk.of("cc:pyramid_chalk"), Blk.of("cc:pyramid_casing"), Masonry.stair(), Blk.of("cc:pyramid_core"),
			Blk.of("cc:pyramid_marked"), Blk.of("cc:pyramid_painted"), Blk.of("cc:pyramid_brick"), Masonry.rope(net.minecraft.core.Direction.Axis.X), Masonry.rope(net.minecraft.core.Direction.Axis.Z), Masonry.level()));
		// What people have laid so far is part of it, wherever the land is made again.
		made.pyramid.field().count(ramp -> Courses.book().stones[ramp]);
		land = made;
		return made;
	}

	@Override
	public @Nullable BlockPos arrivalHint() {
		PyramidLand l = land;
		return l == null ? null : new BlockPos(l.x, 0, l.z + PyramidLand.SOUTH);
	}

	// once a second

	/** Everything the copy does by itself, once a second for each person in it. With nobody there, none of it happens. */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		PyramidLand l = land;
		if (l == null) {
			return;
		}
		beheld(player, level);
		nooks(player, level, l);
		Pyramid.Way way = l.pyramid.way(player.getX() - l.x, player.getZ() - l.z);
		boolean ramp = way != null && Math.abs(player.getY() - PyramidLand.BASE - 1 - l.pyramid.walk(player.getBlockX(), player.getBlockZ()) / 2.0) < 4;
		if (ramp && level.getRandom().nextInt(150) == 0) {
			footprints(player, level, l, way);
		} else if (ramp && level.getRandom().nextInt(150) == 0) {
			strain(player, level, l);
		}
	}

	/** The line, its bob, the far side of the pyramid and the stones on their way are there for whoever only looks on as well. */
	@Override
	public void beheld(ServerPlayer player, ServerLevel level) {
		if (land != null) {
			PlumbLine.wake(level, land);
			Courses.wake(level, land);
		}
	}

	/** The rope of a sledge goes tight, as if somebody far up had taken the strain, and creaks. Then it falls down again. */
	private static void strain(ServerPlayer player, ServerLevel level, PyramidLand l) {
		Vec3 nearest = null, along = null;
		for (int ramp = 0; ramp < 4; ramp++) {
			HaulWay way = new HaulWay(ramp, 0);
			for (int k = 0; k < Pyramid.SLEDGES; k++) {
				double s = HaulWay.begin(Pyramid.along(k));
				Vec3 up = way.way(s), at = way.at(s).add(-up.z * (Pyramid.WAITING - Pyramid.GOING), 0, up.x * (Pyramid.WAITING - Pyramid.GOING)).add(l.x, PyramidLand.BASE + 1, l.z).add(up.scale(4.2));
				double far = at.distanceTo(player.position());
				if (far < 30 && (nearest == null || far < nearest.distanceTo(player.position())) && !Pyramid.corner(Pyramid.along(k)) && stands(level, l, ramp, k)) {
					nearest = at;
					along = up;
				}
			}
		}
		if (nearest == null) {
			return;
		}
		Vec3 up = along, from = nearest, side = new Vec3(-up.z, 0, up.x);
		Scene scene = Scene.at(level, from).budget(SceneVfx.Kind.COSMETIC, 2);
		for (int i = -1; i <= 1; i += 2) {
			Vec3 a = side.scale(i * 1.4).add(0, 0.7, 0), slack = side.scale(i * 1.9).add(0, 0.08, 0), b = side.scale(i * 0.5).add(up.scale(46)).add(0, 1.3, 0);
			var rope = scene.add(Displays.viewRange(Displays.skyLit(Displays.block(Blk.of("brown_wool"), rope(slack, slack.add(up.scale(8)), 0.09f))), 3));
			scene.at(4, () -> scene.tween(rope, rope(a, b, 0.09f), 6));
			for (int shiver = 0; shiver < 13; shiver++) {
				double off = (shiver % 2 == 0 ? 0.16 : -0.16) * (1 - shiver / 13.0);
				scene.at(12 + shiver * 4, () -> scene.tween(rope, rope(a, b.add(0, off, 0), 0.09f), 4));
			}
			scene.at(68, () -> scene.tween(rope, rope(slack, slack.add(up.scale(9)), 0.09f), 7));
			scene.at(90, () -> scene.tween(rope, rope(slack, slack.add(up.scale(0.05)), 0.001f), 8));
		}
		scene.at(4, () -> Acts.sound(level, from, "item.lead.tied", 1.6, 0.5));
		scene.at(10, () -> Acts.sound(level, from, "entity.creaking.sway", 1.5, 0.5));
		scene.at(34, () -> Acts.sound(level, from, "block.wooden_door.open", 1.2, 0.5));
		scene.at(52, () -> Acts.sound(level, from, "entity.creaking.sway", 1.5, 0.7));
		scene.at(70, () -> Acts.sound(level, from, "block.sand.fall", 1.4, 0.6));
		scene.lifetime(100).start();
	}

	/** Whether there is a stone on a sledge. */
	private static boolean stands(ServerLevel level, PyramidLand l, int ramp, int k) {
		int[] at = Pyramid.onSledge(ramp, k, 0, 2);
		return !level.getBlockState(l.pyramid.at(at[0], Pyramid.stand(Pyramid.along(k)) + 3, at[1])).isAir();
	}

	private static Xf rope(Vec3 from, Vec3 to, float thick) {
		Vec3 way = to.subtract(from);
		return Xf.at(from.add(way.scale(0.5))).aim(way.x, way.y, way.z).scale(thick, thick, (float) Math.max(0.01, way.length())).centered();
	}

	/** Sand blows up the ramp ahead of somebody in a line of footprints. Then those blow away as well. */
	private static void footprints(ServerPlayer player, ServerLevel level, PyramidLand l, Pyramid.Way way) {
		HaulWay up = new HaulWay(way.ramp(), 0);
		double s = HaulWay.begin(way.along()) + 5, off = Pyramid.GOING - Math.clamp(way.in(), 5, 26) + (way.in() > 15 ? 2.4 : -2.4);
		if (!up.climbs(s) || !up.climbs(s + 13)) {
			return;
		}
		Vec3 first = up.at(s).add(l.x, PyramidLand.BASE + 1, l.z);
		Scene scene = Scene.at(level, first).budget(SceneVfx.Kind.COSMETIC, 14).javaOnly();
		for (int i = 0; i < 14; i++) {
			Vec3 on = up.way(s + i * 0.9), side = new Vec3(-on.z, 0, on.x), flat = up.at(s + i * 0.9).add(side.scale(-off + (i % 2 == 0 ? 0.26 : -0.26)));
			double y = l.pyramid.walk(l.x + (int) Math.floor(flat.x), l.z + (int) Math.floor(flat.z)) / 2.0;
			Vec3 at = new Vec3(flat.x + l.x, PyramidLand.BASE + 1.03 + y, flat.z + l.z), spot = at.subtract(first);
			float turn = (float) Math.toDegrees(Math.atan2(-on.x, -on.z));
			boolean mirrored = i % 2 == 0;
			var foot = scene.add(Displays.skyLit(Displays.item(PlumbSight.stack("foot", 0xFFFFFF), Xf.at(spot).scale(0.001f))));
			scene.at(4 + i * 7, () -> {
				scene.tween(foot, Xf.at(spot).rotY(turn).scale(mirrored ? -0.62f : 0.62f, 0.62f, 0.62f), 1);
				level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blk.of("cc:pyramid_sand")), at.x, at.y + 0.05, at.z, 5, 0.12, 0.02, 0.12, 0.02);
				Acts.sound(level, at, "block.sand.step", 0.9, 0.8);
			});
			scene.at(120 + i * 4, () -> {
				scene.tween(foot, Xf.at(spot.add(on.scale(0.6))).rotY(turn).scale(0.001f), 9);
				level.sendParticles(new DustParticleOptions(SAND, 1.0f), at.x, at.y + 0.1, at.z, 5, 0.2, 0.05, 0.2, 0.02);
			});
		}
		scene.at(118, () -> Acts.sound(level, first, "entity.breeze.idle_ground", 0.9, 0.6));
		scene.lifetime(190).start();
	}

	// what was left lying about

	/** A corner where the people sent here left something: the ground it covers, what is in its boxes and what is in its book. */
	private record Nook(BlockPos low, BlockPos high, String loot, String title, List<String> pages) {
		static Nook of(BlockPos a, BlockPos b, String loot, String title, String... pages) {
			return new Nook(new BlockPos(Math.min(a.getX(), b.getX()), Math.min(a.getY(), b.getY()), Math.min(a.getZ(), b.getZ())),
				new BlockPos(Math.max(a.getX(), b.getX()), Math.max(a.getY(), b.getY()), Math.max(a.getZ(), b.getZ())), loot, title, List.of(pages));
		}
	}

	private static List<Nook> nooks(PyramidLand l) {
		if (nooksOf == l) {
			return nooks;
		}
		List<Nook> made = new ArrayList<>();
		BlockPos camp = l.pyramid.camp().low();
		made.add(Nook.of(camp, camp.offset(17, 6, 17), "pyramid_post", "Haul Log",
			"DAY 1. We came for the level. It is on a stone in the middle of the middle and nobody has touched it. Everything else here is square. We have checked and we have checked. We rather like it.",
			"DAY 3. Went up to have a look at the top. It is not finished. Somebody said that was a shame.",
			"DAY 6. First stone up. Two days, nine of us on one rope and a good deal of advice. It went in like a drawer.",
			"DAY 8. Worked out the bob. When it goes south everything goes south. We haul when it is with us and we sit down when it is not.",
			"DAY 19. Eleven stones. We have done the sum. At this rate it is nine hundred years. Cook asked if that was with or without Sundays.",
			"DAY 31. Halfway up the third ramp with number twelve. Tied it off round a post for the night. It is a very good knot."));
		BlockPos level = l.pyramid.at(0, PyramidInside.LEVEL_H + 1, PyramidInside.LEVEL_B);
		made.add(Nook.of(level.offset(-20, 0, -8), level.offset(12, 3, 8), "pyramid_subject", "Do Read This First",
			"This is it. Three sticks and a string. It was lying in a pit in E-11 with the bob still going to and fro and nobody anywhere near it.",
			"It is for finding out whether a thing is level. The copying looked at that and asked itself what would need it the most.",
			"It is the only thing in the whole place that is never level. Put a finger on the bob and it stops. So does the big one.",
			"Before you do that, ask whether anybody is leaning on something."));
		for (WorkTown.Lot lot : l.town.lots()) {
			BlockPos a = l.town.at(lot, 0, 0, 1), b = l.town.at(lot, lot.wide() - 1, lot.deep() - 1, 3);
			switch (lot.kind()) {
				case "great" -> made.add(Nook.of(a, b, "pyramid_lots", "The Drawings",
					"There are two thousand drawings in this room. We have been through about half. They are all of the same pyramid.",
					"The first sheet is a small one with a step in it. Each sheet after that is one course more. The last sheet is not the last one. There is paper under it.",
					"Written in the margin of every one of them, in red: STILL SHORT."));
				case "bakery" -> made.add(Nook.of(a, b, "pyramid_lots", "Ovens",
					"Every oven is cold. The loaves are in the moulds and they have risen.",
					"We lit one. The bread was done at once, as if it had only been waiting to be asked. It is good bread."));
				case "hall" -> made.add(lot.number() == 0 ? Nook.of(a, b, "pyramid_lots", "Forty Places",
					"Forty places to lie down in every hall. Each mat has a shape in it.", "We each tried one. They fit.") : Nook.of(a, b, "pyramid_lots", ""));
				case "smiths" -> made.add(Nook.of(a, b, "pyramid_lots", ""));
				default -> {
				}
			}
		}
		nooksOf = l;
		nooks = List.copyOf(made);
		return nooks;
	}

	/** Puts the book on the stand and fills the boxes the first time somebody comes near. A changed block under the floor remembers it. */
	private static void nooks(ServerPlayer player, ServerLevel level, PyramidLand l) {
		for (Nook nook : nooks(l)) {
			BlockPos low = nook.low, high = nook.high, sign = low.below(4);
			if (player.getX() < low.getX() - 26 || player.getX() > high.getX() + 26 || player.getZ() < low.getZ() - 26 || player.getZ() > high.getZ() + 26 || !level.hasChunksAt(low, high)
				|| level.getBlockState(sign).is(Blocks.PACKED_MUD)) {
				continue;
			}
			level.setBlock(sign, Blocks.PACKED_MUD.defaultBlockState(), Block.UPDATE_CLIENTS);
			for (BlockPos at : BlockPos.betweenClosed(low, high)) {
				BlockState state = level.getBlockState(at);
				if (state.is(Blocks.LECTERN) && !nook.pages.isEmpty() && level.getBlockEntity(at) instanceof LecternBlockEntity block) {
					block.setBook(book(nook.title, nook.pages));
					level.setBlock(at.immutable(), state.setValue(LecternBlock.HAS_BOOK, true), Block.UPDATE_ALL);
				} else if ((state.is(Blocks.BARREL) || state.is(Blocks.CHEST)) && level.getBlockEntity(at) instanceof Container box && box.isEmpty()) {
					SiteLoot.fill(box, nook.loot, nook.loot, level.getRandom());
				}
			}
		}
	}

	private static ItemStack book(String title, List<String> pages) {
		ItemStack stack = new ItemStack(Items.WRITTEN_BOOK);
		List<Filterable<Component>> text = pages.stream().map(page -> Filterable.passThrough((Component) Component.literal(page))).toList();
		stack.set(DataComponents.WRITTEN_BOOK_CONTENT, new WrittenBookContent(Filterable.passThrough(title), "unsigned", 0, text, true));
		return stack;
	}

	// content

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		Masonry.register();
		if (!hooked) {
			hooked = true;
			PlumbLine.hook();
			BackBob.hook();
		}
		kit.block("pyramid_sand", "White Sand", 0.5, 0, "It was the inside of a hill until somebody wanted the hill. It runs to whichever side is lower today.");
		kit.block("pyramid_chalk", "Chalk", 1.2, 0, "Soft, white and full of very small shells. Everything here was cut out of this and it looks none the smaller for it.");
		kit.block("pyramid_casing", "Casing Stone", 2.0, 0, "Rubbed with sand until it shone. You could not get a knife between two of them, and there are knife marks where people tried.");
		kit.block("pyramid_core", "Rough Stone", 1.8, 0, "Squared by eye and hidden behind better ones. Two million of these and nobody was ever going to see them.");
		kit.block("pyramid_marked", "Marked Stone", 1.8, 0, "A level in red paint. It says that this one is straight, and which way up.");
		kit.block("pyramid_painted", "Red Line", 1.8, 0, "Ochre, put on along a string. It is where something is going to be.");
		kit.block("pyramid_brick", "Straw Brick", 1.2, 0, "River mud and chopped straw, left in the sun. There is a dog's paw in one of them. There is no dog.");
		kit.ore("pyramid_rampstone", "Rampstone", 0, 8, 150, 0, Items.RAW_IRON, "It breaks at one angle and no other. Set a piece down flat and by the morning it has leaned itself up.");
		kit.ore("pyramid_casing_silver", "Casing Silver", 1, -20, 120, 0, Items.RAW_IRON, "Silver in sheets as thin as a wall of paint. Every one of them has a finished side.");
		kit.ore("pyramid_haulcopper", "Haulcopper", 2, -50, 60, 0, Items.RAW_COPPER, "Copper in long twists, the way a rope is laid. It gives a little when you pull and then it does not.");
		kit.ore("pyramid_capstone_gold", "Capstone Gold", 3, -64, 24, 3, Items.RAW_GOLD, "It only grows to a point. Four sides, one slope. Somebody has always broken off the very tip.");
		kit.part("pyramid_bob_point", "Point of the Bob", Items.COPPER_INGOT, "The last hand's breadth of the great bob, where all that weight comes down to nothing. It is sharp. It was never meant to touch anything.");

		armour(kit, act);
		weapons(kit, act);

		kit.tool(ItemKind.PICKAXE, "pyramid_pounder", "Quarry Pounder", "A ball of black stone on a stick. It does not cut. It asks the same question until the rock gives in.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "pyramid_adze", "Sledge Adze", "For squaring runners. The blade is tied on with wet hide that shrank. It has outlived the hide, the tree and the sledge.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "pyramid_float", "Plaster Float", "For the white stuff that goes between two stones. There is no room for it there and it goes in all the same.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "pyramid_flood_hoe", "Flood Hoe", "For the week after the river has been over the field. Some weeks here it has been over it twice.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "pyramid_mooring_line", "Mooring Line", "A barge's rope, a pole and a bent copper pin. It was not made for fish. They are used to that sort of thing by now.", null, INTELLIGENCE, 20);

		kit.charm("pyramid_boning_rods", "Boning Rods", Items.STICK, "Three rods of one length and a string. Two hold it tight and the third finds out whether the stone is flat. It never is.",
			"While you stand higher than the nearest enemy within 20 blocks you have 65 more Strength.", player -> {
				LivingEntity near = Gear.nearestEnemy(player, player.position(), 20);
				if (near != null && player.getY() > near.getY() + 0.4) {
					act.buff(player, "pyramid_boning_rods", 1.5, STRENGTH, 65);
				}
			}, STRENGTH, 15, SPEED, 5);
		kit.charm("pyramid_paint_pot", "Pot of Red Paint", Items.DYE.pick(net.minecraft.world.item.DyeColor.RED), "For the mark that says this one is straight. There is a thumb in it, from before it dried. It has not dried.",
			"Every five seconds in which nothing hits you paints a line on you, up to four. Each is 35 Defense. A hit rubs one off.", player -> {
				Painted on = PAINTED.computeIfAbsent(player.getUUID(), id -> new Painted());
				if (player.hurtTime > 0) {
					on.lines = on.clean > 1 ? Math.max(0, on.lines - 1) : on.lines;
					on.clean = 0;
				} else if (++on.clean % 5 == 0) {
					on.lines = Math.min(4, on.lines + 1);
				}
				if (on.lines > 0) {
					act.buff(player, "pyramid_paint_pot", 1.5, DEFENSE, 35 * on.lines);
				}
			}, DEFENSE, 15, HEALTH, 30);
		kit.food("pyramid_cone_loaf", "Cone Loaf", Items.BREAD, "Baked in a pot with a point at the bottom, so it will not stand up. They come in pairs and lean on each other.", "Eat",
			"Heals 26% of your health and gives 55 more Strength for 35 seconds.", 40, player -> {
				Acts.heal(player, 0.26);
				act.buff(player, "pyramid_cone_loaf", 35, STRENGTH, 55);
			}, "minecraft:wheat", 4);
		kit.food("pyramid_barley_beer", "Barley Beer", Items.HONEY_BOTTLE, "Three jars a day and it was always the same jar. It is thick, a bit sour and about half of it is bread.", "Drink",
			"Heals 10% of your health and gives 80 more Defense for 45 seconds. For the first six of them you sway a little.", 30, player -> {
				Acts.heal(player, 0.10);
				act.buff(player, "pyramid_barley_beer", 45, DEFENSE, 80);
				Acts.effect(player, MobEffects.NAUSEA, 6, 1);
			}, "minecraft:wheat", 2, "minecraft:sugar", 1);
		kit.odd("pyramid_hand_level", "Hand Level", Items.STICK, "Three sticks as long as a finger and a bead on a thread. The bead does not hang down. It hangs towards whatever you are looking at.",
			Kit.click("Down Is There", 45, 14, "For two and a half seconds down is where you are looking, and you fall that way. Up counts. Sneak to stop. After that you come down softly.", GreatPyramid::fall));

		creatures(kit);
		sites(kit);
	}

	private static void armour(Kit kit, Acts act) {
		kit.armour(ARMOUR, "Cased", new String[] {"Gilt Capstone", "Cased Coat", "Coursed Kilt", "Footing Stones"}, 0xE9E3D2, 1.0,
				"Plates laid in courses, each a hand further in than the one below. The lower ones are cased in white and the upper ones never were. The helmet comes to a point and is gilt. An A-frame stands on the back with a bob in it, and it swings when you walk.",
				HEALTH, 40, DEFENSE, 20, STRENGTH, 10)
			.two("Bonded. +50 Defense and +15 Strength.", DEFENSE, 50, STRENGTH, 15)
			.four("Full Swing. The bob on your back swings wider while you walk. At its widest, after six seconds, it is worth 95 Strength. Stand still for two and it comes to rest. Nothing that leans can push you.", HEALTH, 60)
			.always(player -> {
				double wide = BackBob.wide(player);
				if (wide > 0.05) {
					act.buff(player, "pyramid_full_swing", 1.5, STRENGTH, Math.round(wide * 95));
				}
			})
			.on(1, Ability.of("Lets Go", Trigger.ON_HIT, "With the whole set worn and the bob at its widest, your next hit lets go of it. It comes round you once at the end of its line and hits everything within six blocks for 260.", use -> {
				ServerPlayer player = use.player();
				if (Gear.setForm(player, ARMOUR) <= 0 || BackBob.wide(player) < 0.99) {
					return false;
				}
				BackBob.spend(player);
				round(player, act, 6, 260, 16);
				return true;
			}).cooldown(8)).winged().make();
	}

	/** A bob on a line goes once round somebody and takes along what it meets. */
	private static void round(ServerPlayer player, Acts act, double radius, double damage, int ticks) {
		ServerLevel level = player.level();
		double start = Math.toRadians(player.getYRot()) + Math.PI / 2 - 0.9;
		Scene scene = Scene.on(player).budget(SceneVfx.Kind.COSMETIC, 2);
		var line = scene.add(Displays.block(Blk.of("brown_wool"), Xf.identity().scale(0.001f)));
		var bob = scene.add(Displays.item(PlumbSight.stack("bob_small", 0xFFFFFF), Xf.identity().scale(0.001f)));
		Set<LivingEntity> hit = new HashSet<>();
		scene.every(1, () -> {
			double turn = start + scene.age() / (double) ticks * Math.PI * 2, out = radius * Math.min(1, 0.4 + scene.age() / 5.0);
			Vec3 way = new Vec3(Math.cos(turn), 0, Math.sin(turn)), hand = new Vec3(0, 1.1, 0), end = way.scale(out).add(0, 0.9, 0);
			scene.tween(line, rope(hand, end, 0.05f), 1);
			scene.tween(bob, Xf.at(end).rotate(new org.joml.Quaternionf().rotationTo(0, -1, 0, (float) way.x, -0.05f, (float) way.z)).scale(1.5f), 1);
			Vec3 at = player.position().add(end);
			level.sendParticles(new DustParticleOptions(BRONZE, 1.5f), at.x, at.y, at.z, 3, 0.2, 0.2, 0.2, 0);
			Vec3 on = new Vec3(-way.z, 0, way.x);
			for (LivingEntity each : Gear.nearby(level, player.position(), radius + 1.2, Gear.enemies(player))) {
				Vec3 off = each.position().subtract(player.position()).multiply(1, 0, 1);
				double angle = off.lengthSqr() < 0.01 ? 0 : Math.acos(Math.clamp(off.normalize().dot(way), -1, 1));
				if (angle < Math.PI / ticks * 1.6 && hit.add(each)) {
					act.strike(player, each, damage);
					if (!Gear.resistsControl(each)) {
						each.setDeltaMovement(on.scale(0.9).add(0, 0.25, 0));
						each.needsSync = true;
					}
					Acts.sound(level, each.position(), "block.copper.hit", 1.4, 0.6);
				}
			}
		});
		scene.lifetime(ticks).start();
		Acts.sound(player, "item.trident.riptide_1", 0.8, 0.6);
		Acts.sound(player, "block.chain.place", 1.2, 0.6);
	}

	private static void weapons(Kit kit, Acts act) {
		kit.gear("pyramid_bob_line", "The Bob on Its Line", ItemKind.MACE, true, "A hand's span of bronze at the end of eleven spans of cord. It always knows the way down and it would sooner be there. You are what is keeping it.",
			List.of(Kit.click("Come Round", 60, 8, "The bob goes round you once, seven blocks out. It hits everything it meets for 330 and takes it along the way it is going.", player -> round(player, act, 7, 330, 14))),
			DAMAGE, 215, STRENGTH, 90, CRIT_CHANCE, 20, CRIT_DAMAGE, 65);
		kit.gear("pyramid_slab_saw", "Slab Saw", ItemKind.SWORD, false, "A long copper blade with no teeth on it. The sand does the cutting. The last lid took eleven days.",
			List.of(Kit.click("Three Strokes", 55, 9, "Three strokes ten blocks long, a third of a second apart, each wherever you are looking by then. Each cuts for 115. Whatever all three have cut is cut for 230 more.", player -> {
				Map<LivingEntity, Integer> cut = new HashMap<>();
				for (int i = 0; i < 3; i++) {
					boolean last = i == 2;
					Tasks.later(1 + i * 7, () -> {
						if (!player.isAlive()) {
							return;
						}
						act.lance(player, SAND, 10, 3.4, 115).forEach(each -> cut.merge(each, 1, Integer::sum));
						Acts.sound(player, "block.grindstone.use", 1.0, last ? 1.5 : 1.2);
						if (last) {
							cut.forEach((each, times) -> {
								if (times == 3 && each.isAlive()) {
									act.strike(player, each, 230);
									player.level().sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blk.of("cc:pyramid_sand")), each.getX(), each.getY(0.5), each.getZ(), 40, 0.3, 0.5, 0.3, 0.1);
								}
							});
						}
					});
				}
			})), DAMAGE, 200, STRENGTH, 85, CRIT_DAMAGE, 50);
		kit.gear("pyramid_lever", "The Long Lever", ItemKind.SPEAR, false, "Oak with a copper foot, for a stone that has to go a finger further. It always has to go a finger further.",
			List.of(Kit.click("A Finger Further", 55, 9, "You put the foot of it under the ground eight blocks ahead. Everything within three and a half blocks of there takes 210 and goes up in the air, and coming down it takes 160 more.", player -> {
				Vec3 at = Acts.aim(player, 8);
				act.eruption(player, at, BRONZE, 3.5, 9, 210, Blk.of("cc:pyramid_core"), hits -> {
					Acts.sound(player.level(), at, "block.deepslate.break", 1.6, 0.6);
					hits.forEach(each -> {
						if (!Gear.resistsControl(each)) {
							each.setDeltaMovement(each.getDeltaMovement().multiply(0.3, 0, 0.3).add(0, 0.95, 0));
							each.needsSync = true;
						}
						Tasks.later(24, () -> {
							if (each.isAlive()) {
								act.strike(player, each, 160);
								Acts.sound(each, "block.deepslate.place", 1.4, 0.6);
							}
						});
					});
				});
			})), DAMAGE, 195, STRENGTH, 95, CRIT_CHANCE, 15, DEFENSE, 15);
		kit.gear("pyramid_rope_bow", "Rope Bow", ItemKind.BOW, false, "It is strung with hauling rope and it takes two people to draw. You are doing very well.",
			List.of(Kit.swing("Haul", 50, 7, "A rope goes out up to 30 blocks. What it catches takes 300 and is hauled to your feet. If that is too heavy, or is a wall, you are hauled to it.", player -> haul(player, act))),
			DAMAGE, 200, STRENGTH, 90, CRIT_CHANCE, 15, CRIT_DAMAGE, 55);
		kit.gear("pyramid_setting_staff", "Setting-Out Staff", ItemKind.STAFF, false, "A rod with a cubit cut into it and a red line down one side. Whatever it has stood on is square. Birds avoid it.",
			List.of(Kit.click("Lay It True", 60, 7, "Four stones come down on the corners of a square seven blocks wide where you look, within 24, for 170 each. Then the one that goes in the middle, for 380.", player -> lay(player, act))),
			DAMAGE, 84, INTELLIGENCE, 224);
	}

	private static void haul(ServerPlayer player, Acts act) {
		ServerLevel level = player.level();
		LivingEntity caught = Gear.aimedEnemy(player, 30);
		Vec3 at = caught == null ? Acts.aim(player, 30) : caught.position().add(0, caught.getBbHeight() * 0.5, 0), from = player.position().add(0, 1.1, 0), way = at.subtract(from);
		Scene scene = Scene.at(level, from).budget(SceneVfx.Kind.COSMETIC, 1);
		var line = scene.add(Displays.block(Blk.of("brown_wool"), rope(Vec3.ZERO, way.scale(0.05), 0.07f)));
		scene.at(1, () -> scene.tween(line, rope(Vec3.ZERO, way, 0.07f), 3));
		scene.at(6, () -> scene.tween(line, rope(caught == null || Gear.resistsControl(caught) ? way.scale(0.95) : Vec3.ZERO, caught == null || Gear.resistsControl(caught) ? way : way.scale(0.05), 0.07f), 8));
		scene.lifetime(16).start();
		Acts.sound(player, "entity.fishing_bobber.throw", 1.2, 0.5);
		boolean held = caught != null || way.length() < 29.5;
		Tasks.later(5, () -> {
			if (!held || !player.isAlive()) {
				return;
			}
			Acts.sound(level, at, "item.lead.tied", 1.6, 0.6);
			if (caught != null) {
				act.strike(player, caught, 300);
			}
			if (caught != null && !Gear.resistsControl(caught)) {
				caught.setDeltaMovement(player.position().subtract(caught.position()).multiply(0.17, 0.08, 0.17).add(0, 0.3, 0));
				caught.needsSync = true;
				return;
			}
			Vec3 pull = at.subtract(player.position());
			player.setDeltaMovement(pull.scale(Math.min(0.17, 2.6 / Math.max(1, pull.length()))).add(0, 0.34, 0));
			player.connection.send(new ClientboundSetEntityMotionPacket(player));
			player.resetFallDistance();
		});
	}

	private static void lay(ServerPlayer player, Acts act) {
		ServerLevel level = player.level();
		Vec3 at = Acts.aim(player, 24), look = player.getLookAngle().multiply(1, 0, 1), ahead = look.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : look.normalize(), side = new Vec3(-ahead.z, 0, ahead.x);
		float turn = (float) Math.toDegrees(Math.atan2(ahead.x, ahead.z));
		Scene scene = Scene.at(level, at).budget(SceneVfx.Kind.COSMETIC, 5);
		for (int i = 0; i < 5; i++) {
			boolean middle = i == 4;
			int lands = middle ? 34 : 10 + i * 5;
			Vec3 spot = middle ? Vec3.ZERO : ahead.scale(i < 2 ? 3 : -3).add(side.scale(i % 3 == 0 ? 3 : -3));
			float size = middle ? 2.2f : 1.25f;
			var stone = scene.add(Displays.item(PlumbSight.stack(middle ? "stone" : "stone_rough", 0xFFFFFF), Xf.at(spot.add(0, 13, 0)).rotY(turn).scale(0.001f)));
			scene.at(Math.max(1, lands - 9), () -> scene.tween(stone, Xf.at(spot.add(0, 12, 0)).rotY(turn).scale(size), 1));
			scene.at(lands - 6, () -> scene.tween(stone, Xf.at(spot).rotY(turn).scale(size), 6));
			scene.at(lands + (middle ? 26 : 40), () -> scene.tween(stone, Xf.at(spot.add(0, -2.5, 0)).rotY(turn).scale(size), 8));
			act.blast(player, at.add(spot), middle ? RED : SAND, middle ? 4 : 2.2, lands, middle ? 380 : 170, hits -> {
				Acts.sound(level, at.add(spot), "block.deepslate.place", middle ? 2 : 1.4, middle ? 0.5 : 0.8);
				level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blk.of("cc:pyramid_sand")), at.x + spot.x, at.y + 0.2, at.z + spot.z, middle ? 60 : 24, 1, 0.1, 1, 0.1);
			});
		}
		scene.lifetime(72).start();
	}

	/** Whether somebody is falling the way they look. */
	static boolean falls(ServerPlayer player) {
		return FALLS.getOrDefault(player.getUUID(), 0L) > player.level().getGameTime();
	}

	private static void fall(ServerPlayer player) {
		FALLS.put(player.getUUID(), player.level().getGameTime() + 52);
		boolean[] off = {false};
		for (int i = 0; i < 50; i++) {
			double speed = Math.min(0.66, 0.12 + i * 0.045);
			boolean last = i == 49;
			Tasks.later(1 + i, () -> {
				if (off[0]) {
					return;
				}
				off[0] = !player.isAlive() || player.hasDisconnected() || player.isShiftKeyDown() || last;
				if (off[0]) {
					FALLS.remove(player.getUUID());
					Acts.effect(player, MobEffects.SLOW_FALLING, 6, 1);
					return;
				}
				player.setDeltaMovement(player.getLookAngle().scale(speed));
				player.connection.send(new ClientboundSetEntityMotionPacket(player));
				player.resetFallDistance();
				if (player.tickCount % 3 == 0) {
					Viewers.particle(player.level(), player.position().add(0, 0.8, 0), new DustParticleOptions(SAND, 1.0f), 3, 0.3, 0.4, 0.3, 0);
				}
			});
		}
		Acts.sound(player, "block.copper_bulb.turn_on", 1.2, 0.6);
		Acts.sound(player, "entity.breeze.slide", 1, 0.7);
	}

	private void creatures(Kit kit) {
		hauler = kit.creature(MobType.define("pyramid_hauler", EntityTypes.ZOMBIE).name("Hauler").hp(30).speed(0.85).every(100, mob -> {
			// A figure laid out of rope, and it has more. The line is where it throws it. What it catches it hauls.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 6 && player.distanceToSqr(mob) < 220) {
				Vec3 from = mob.position(), to = from.add(player.position().subtract(from).normalize().scale(13));
				ServerLevel level = (ServerLevel) mob.level();
				Telegraph.line(level, from, to, 1.6, 26, 0xB98A54).onFire(() -> {
					if (!mob.isAlive()) {
						return;
					}
					Scene thrown = Scene.at(level, from).budget(SceneVfx.Kind.COSMETIC, 1);
					var line = thrown.add(Displays.block(Blk.of("brown_wool"), rope(new Vec3(0, 1.2, 0), new Vec3(0, 1.1, 0.1), 0.09f)));
					thrown.at(1, () -> thrown.tween(line, rope(new Vec3(0, 1.2, 0), to.subtract(from).add(0, 0.5, 0), 0.09f), 3));
					thrown.at(7, () -> thrown.tween(line, rope(new Vec3(0, 1.2, 0), new Vec3(0, 1.1, 0.1), 0.09f), 6));
					thrown.lifetime(15).start();
					Acts.sound(level, from, "entity.fishing_bobber.throw", 1.4, 0.5);
					if (player.isAlive() && player.level() == level && near(from, to, player.position()) <= 1.3) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.05).knockback(0));
						Vec3 pull = from.subtract(player.position()).multiply(1, 0, 1);
						player.setDeltaMovement(pull.normalize().scale(Math.min(1.1, pull.length() * 0.16)).add(0, 0.22, 0));
						player.connection.send(new ClientboundSetEntityMotionPacket(player));
						Acts.sound(level, player.position(), "item.lead.tied", 1.4, 0.7);
					}
				});
				Acts.sound(mob, "item.armor.equip_leather", 1.4, 0.5);
			}
		}), Look.suit("pyramid_hauler").withHead());
		roller = kit.creature(MobType.define("pyramid_roller", EntityTypes.SPIDER).name("Stone Roller").hp(24).speed(0.8).every(90, mob -> {
			// A beetle with a ball of stone, and it lets go of it. The ball goes along the line and leaves with whichever way down is.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 9 && player.distanceToSqr(mob) < 300) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 from = mob.position(), lean = PlumbLine.at(level, from), to = from.add(player.position().subtract(from).normalize().scale(14)).add(lean.x * 2, 0, lean.z * 2);
				Telegraph.line(level, from, to, 2, 26, 0xE4DAC2).onFire(() -> {
					if (!mob.isAlive()) {
						return;
					}
					Vec3 way = to.subtract(from);
					Scene ball = Scene.at(level, from).budget(SceneVfx.Kind.COSMETIC, 1);
					var stone = ball.add(Displays.block(Blk.of("cc:pyramid_chalk"), Xf.at(0, 0.6, 0).scale(1.1f).centered()));
					for (int i = 1; i <= 7; i++) {
						int step = i;
						ball.at(i * 2 - 1, () -> ball.tween(stone, Xf.at(way.x * step / 7, 0.6, way.z * step / 7).aim(way.x, 0, way.z).rotX(step * 74).scale(1.1f).centered(), 2));
					}
					ball.lifetime(17).start();
					Sfx.line(level, from.add(0, 0.2, 0), to.add(0, 0.2, 0), new DustParticleOptions(SAND, 1.2f), 0.7);
					Acts.sound(level, from, "block.stone.break", 1.4, 0.6);
					if (player.isAlive() && player.level() == level && near(from, to, player.position()) <= 1.5) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0.9));
					}
				});
				Acts.sound(mob, "entity.spider.step", 1.4, 0.5);
			}
		}), Look.shell("pyramid_roller"));
		MobType clerk = kit.creature(MobType.define("pyramid_clerk", EntityTypes.VINDICATOR).name("The Clerk of Works").hp(50).speed(1.0).scale(1.3).every(80, mob -> {
			// He measures twice and cuts once. The first line runs through you and the second crosses it at right angles, wherever you are by then.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 300) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 first = player.position(), way = first.subtract(mob.position()).multiply(1, 0, 1).normalize(), across = new Vec3(-way.z, 0, way.x);
				measure(mob, player, level, first, way, 26, 0.09);
				Tasks.later(14, () -> {
					if (mob.isAlive() && player.isAlive() && player.level() == level) {
						measure(mob, player, level, player.position(), across, 24, 0.09);
					}
				});
				Acts.sound(mob, "block.wood.hit", 1.6, 0.6);
			}
		}), Look.suit("pyramid_clerk").withHead());
		local(hauler, 6);
		local(roller, 4);
		hunter(clerk);
		body = kit.creature(CopyBoss.body("pyramid_plummet", "The Plummet", EntityTypes.ZOMBIE, 15).speed(0.0), null);
	}

	/** A line through a place, seven blocks each way, that comes down like a rule. */
	private static void measure(net.minecraft.world.entity.Mob mob, ServerPlayer player, ServerLevel level, Vec3 through, Vec3 way, int ticks, double share) {
		Vec3 a = through.subtract(way.scale(7)), b = through.add(way.scale(7));
		Telegraph.line(level, a, b, 1.5, ticks, RED).onFire(() -> {
			if (!mob.isAlive()) {
				return;
			}
			Sfx.line(level, a.add(0, 0.15, 0), b.add(0, 0.15, 0), new DustParticleOptions(RED, 1.8f), 0.35);
			Acts.sound(level, through, "block.wood.place", 1.8, 0.5);
			if (player.isAlive() && player.level() == level && near(a, b, player.position()) <= 1.2) {
				Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * share).knockback(0));
				Acts.effect(player, MobEffects.SLOWNESS, 2, 2);
			}
		});
	}

	/** How far a point is from the line between two others. */
	static double near(Vec3 a, Vec3 b, Vec3 p) {
		Vec3 ab = b.subtract(a);
		double len = ab.lengthSqr(), t = len < 1.0E-6 ? 0 : Math.clamp(p.subtract(a).dot(ab) / len, 0, 1);
		return a.add(ab.scale(t)).distanceTo(p);
	}

	private void sites(Kit kit) {
		site("pyramid_first_try", "The First Try", 3, "pyramid_hauler", "pyramid_hauler", "pyramid_roller");
		site("pyramid_dry_barge", "The Dry Barge", 3, "pyramid_roller", "pyramid_roller", "pyramid_hauler");
		site("pyramid_high_well", "The Standing Well", 3, "pyramid_hauler", "pyramid_roller");
		site("pyramid_small_one", "The Finished One", 2, "pyramid_hauler", "pyramid_hauler");
		kit.loot("pyramid_first_try", Loot.drop("minecraft:string", 3, 10, 0.8), Loot.drop("pyramid_cone_loaf", 1, 3, 0.6), Loot.drop("minecraft:red_dye", 2, 6, 0.5), Loot.rare("pyramid_boning_rods", 0.02));
		kit.loot("pyramid_dry_barge", Loot.drop("minecraft:wheat", 6, 18, 0.8), Loot.drop("pyramid_barley_beer", 1, 3, 0.6), Loot.drop("minecraft:copper_ingot", 4, 12, 0.6), Loot.rare("pyramid_paint_pot", 0.02));
		kit.loot("pyramid_high_well", Loot.drop("pyramid_barley_beer", 1, 4, 0.7), Loot.drop("minecraft:lily_pad", 1, 5, 0.6), Loot.drop("minecraft:bucket", 1, 2, 0.4), Loot.rare("pyramid_paint_pot", 0.02));
		kit.loot("pyramid_small_one", Loot.drop("minecraft:gold_ingot", 2, 7, 0.7), Loot.drop("minecraft:paper", 3, 9, 0.7), Loot.drop("pyramid_cone_loaf", 1, 3, 0.5), Loot.rare("pyramid_boning_rods", 0.03));
		kit.loot("pyramid_setting_floor", Loot.drop("minecraft:gold_ingot", 4, 12, 0.7), Loot.drop("pyramid_barley_beer", 2, 4, 0.8), Loot.drop("minecraft:copper_ingot", 6, 16, 0.8));
		kit.loot("pyramid_subject", Loot.drop("pyramid_cone_loaf", 2, 4, 0.9), Loot.drop("minecraft:gold_ingot", 3, 9, 0.8), Loot.drop("pyramid_hand_level", 1, 1, 0.5), Loot.drop("minecraft:string", 4, 12, 0.7));
		kit.loot("pyramid_post", Loot.drop("pyramid_cone_loaf", 2, 5, 0.8), Loot.drop("pyramid_barley_beer", 1, 4, 0.8), Loot.drop("minecraft:lantern", 1, 3, 0.5), Loot.drop("minecraft:paper", 2, 8, 0.6));
		kit.loot("pyramid_lots", Loot.drop("pyramid_cone_loaf", 1, 3, 0.6), Loot.drop("minecraft:wheat", 3, 12, 0.6), Loot.drop("minecraft:string", 1, 6, 0.5), Loot.drop("minecraft:charcoal", 2, 6, 0.4));
		kit.loot("pyramid_store", Loot.drop("raw_pyramid_casing_silver", 4, 10, 0.8), Loot.drop("raw_pyramid_haulcopper", 3, 9, 0.8), Loot.drop("raw_pyramid_capstone_gold", 2, 6, 0.7), Loot.drop("minecraft:gold_ingot", 4, 14, 0.7),
			Loot.drop("pyramid_barley_beer", 2, 5, 0.6), Loot.drop("pyramid_bob_point", 1, 1, 0.2), Loot.rare("pyramid_boning_rods", 0.06), Loot.rare("pyramid_paint_pot", 0.06));
	}

	@Override
	public @Nullable CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new Plummet(this, body, hauler, roller, level, centre, participants);
	}
}
