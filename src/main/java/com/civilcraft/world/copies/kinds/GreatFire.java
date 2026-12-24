package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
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
import com.civilcraft.world.copies.Flames;
import com.civilcraft.world.copies.Kit;
import com.civilcraft.world.copies.Letter;
import com.civilcraft.world.copies.Notice;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.copies.piece.BurningCity;
import com.civilcraft.world.copies.piece.SetPiece;
import com.civilcraft.world.structure.SiteLoot;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.Filterable;
import net.minecraft.world.Container;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.WrittenBookContent;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LecternBlock;
import net.minecraft.world.level.block.entity.LecternBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Copy D12, The Great Fire. Subject: one ember from a baker's oven in C-12, still hot. A timber city on a broad river that is burning
 * and never burnt, the fire gold and orange and smelling of bread. The streets are narrow and lean until the gables nearly touch, a bridge
 * of houses crosses the river and a cathedral on the hill has a spire alight like a candle. The one thing only this copy does is the fire
 * itself: whatever lies in it for a while comes out fired, a grade better than a furnace makes it, and a house can be pulled down with a
 * fire hook for its timbers and what was left in it, at the cost of being noticed sooner. The heat wears on anyone who stays in the lanes.
 */
public final class GreatFire extends Copy {
	private static final String[] PARTS = {"burning_lanes", "black_river", "scorched_commons", "far_fields"};
	private static final int EMBER = 0xE8601C;
	private static final int BASE = 44;
	/** The city, from the land that was made last. */
	private static volatile SetPiece city;
	private static final Map<UUID, Integer> HEAT = new HashMap<>();
	private static final Map<UUID, Long> RAIN = new HashMap<>();
	private static final Map<UUID, Integer> BREAKS = new HashMap<>();
	private static final Map<Integer, Integer> IN_FIRE = new HashMap<>();
	private static final Set<Long> OPENED = new HashSet<>();
	private static boolean hooked;
	private static Acts acts;
	private static MobType bucketHand;
	private static MobType hound;
	private static MobType body;
	private static final String[] DIARIES = {
		"Wednesday. The baker says his oven was banked at nine. He says it to everyone. Nobody has asked him.",
		"We moved the beds down to the ground floor. The fire has been under them all week and the sheets are not warm.",
		"A penny a bucket from the steps. Nobody has been paid yet and nobody has stopped carrying.",
		"The cat sits in the window of the third floor. The window is afire. The cat has not moved since the bells.",
		"Mother says to leave the door open for the neighbours. The neighbours have not come back through it.",
		"I have written to my sister three times. The post cart stands in the lane with its horse and nobody.",
		"Counted the plates. Twelve. Counted again. Twelve. The soup is still hot.",
		"Bread is rising in every house on the lane. It has been rising since the first bell.",
		"Hung the washing at noon. It is dry and it is not scorched. I do not know what to make of it.",
		"The parish pump is two streets down. We are on the sixth street. The buckets go up and the buckets come back full.",
		"Every house has its fire lit and every house has its fire out. I stopped trying to tell which.",
		"Wrote my name on the wall in soot. It is still there. So is the wall."};
	private static final String[] CONTAINERS = {"Bread bin", "Linen chest", "Flour barrel", "Kindling box", "Tallow barrel", "Button tin"};

	public GreatFire() {
		super(Letter.D, 12, "The Great Fire", 0xE8601C);
	}

	@Override
	public String subject() {
		return "one ember from a baker's oven in C-12, still hot";
	}

	@Override
	public String arrival() {
		return "Reading: hot. Bread, and something much larger burning.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:jetty_hearthstone", "cc:jetty_ash", "cc:jetty_clinker");
	}

	@Override
	public String bossPlace() {
		return "jetty_firebreak";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Cinders(seed);
	}

	@Override
	public BlockPos arrivalHint() {
		SetPiece c = city;
		return c == null ? null : new BlockPos(c.x, 0, c.z + BurningCity.TO_Z - 40);
	}

	// the land

	/** Open ground of ash and dry grass round the city, with a haystack alight now and then. Inside the city's rectangle it is the piece's. */
	private static final class Cinders extends Land {
		private final BlockState bed = b("bedrock"), rock = b("cc:jetty_hearthstone"), ash = b("cc:jetty_ash"), clinker = b("cc:jetty_clinker"), grass = b("grass_block"),
			dirt = b("dirt"), hay = b("hay_block"), log = b("dark_oak_log[axis=y]"), fence = b("dark_oak_fence"), tuft = b("short_grass"), lantern = b("lantern");
		private final BlockState flame;
		private final SetPiece piece;

		Cinders(long seed) {
			super(seed);
			flame = Flames.block().defaultBlockState();
			piece = BurningCity.city(seed, BASE, new BurningCity.Palette(flame, clinker, ash, rock));
			city = piece;
		}

		@Override
		public int seaLevel() {
			return 0;
		}

		@Override
		public List<SetPiece> pieces() {
			return List.of(piece);
		}

		private int own(int x, int z) {
			double far = Noise.step(80, 400, piece.outside(x, z));
			return (int) Math.round(BASE + 1 + far * (7 * Noise.layers(seed ^ 3, x, z, 150, 3) + 5 * Noise.ridge(seed ^ 4, x, z, 90) + 5));
		}

		@Override
		public int surface(int x, int z) {
			return piece.surface(x, z, own(x, z));
		}

		@Override
		public int biome(int x, int z) {
			return BurningCity.kind(x - piece.x, z - piece.z);
		}

		@Override
		public void column(Column c) {
			int top = own(c.x, c.z);
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top - 4, rock);
			c.fill(top - 3, top - 1, Noise.at(seed ^ 6, c.x, c.z, 50) > 0.2 ? clinker : ash);
			c.set(top, Noise.at(seed ^ 9, c.x, c.z, 70) > -0.25 ? grass : ash);
		}

		@Override
		public void dress(Dresser d) {
			for (int biome = 2; biome <= 3; biome++) {
				d.scatter(1.2, biome, (x, y, z) -> d.patch(x, y, z, 6, 10, tuft));
				d.scatter(0.05, biome, (x, y, z) -> {
					d.blob(x, y, z, 2.2, 1.4, 2.2, 0.1, false, hay);
					d.set(x, y + 3, z, flame);
				});
				d.scatter(0.08, biome, (x, y, z) -> {
					int height = d.range(5, 9);
					d.post(x, y, z, height, log);
					d.set(x, y + height, z, flame);
					d.beam(x, y + height - 2, z, x + 3, y + height - 4, z + 1, 0, 1, fence);
				});
				d.scatter(0.02, biome, (x, y, z) -> {
					d.post(x, y, z, 3, fence);
					d.set(x, y + 3, z, lantern);
				});
			}
		}
	}

	// once a second

	/**
	 * Once a second for each person. Sparks drift through the air, the heat builds on anyone who stays in the lanes and is shed in water,
	 * the ledger and the cache are laid out at the baker's and by the bucket line, and whatever lies in a flame for a while comes out fired.
	 * Small wrong things: rain that hisses and puts nothing out, the bells rung backwards and a loaf on a sill.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		SetPiece c = city;
		if (c == null) {
			return;
		}
		Vec3 here = player.position();
		long now = level.getGameTime();
		int lx = (int) Math.floor(here.x) - c.x, lz = (int) Math.floor(here.z) - c.z;
		boolean lanes = BurningCity.kind(lx, lz) == 0;
		sparks(player, level, lanes);
		heat(player, level, lanes);
		dress(level, player, c);
		fired(level, player);
		Long until = RAIN.get(player.getUUID());
		if (until != null && now < until) {
			for (int i = 0; i < 10; i++) {
				level.sendParticles(player, ParticleTypes.RAIN, false, true, here.x + level.getRandom().nextInt(21) - 10, here.y + 5, here.z + level.getRandom().nextInt(21) - 10, 2, 0.1, 0.3, 0.1, 0);
			}
			Acts.sound(level, here.add(0, 3, 0), "block.fire.extinguish", 0.5, 1.4);
		}
		int roll = level.getRandom().nextInt(1200);
		if (roll < 2) {
			RAIN.put(player.getUUID(), now + 1200);
			Txt.actionBar(player, "&7Rain falls on the roofs and hisses. Nothing goes out.");
		} else if (roll < 4 && lanes) {
			for (int i = 0; i < 6; i++) {
				double pitch = 1.6 - 0.15 * i;
				Tasks.later(i * 10, () -> Acts.sound(level, here.add(0, 20, 0), "block.bell.use", 2.0, pitch));
			}
			Txt.actionBar(player, "&7The bells ring a peal. It runs backwards.");
		} else if (roll < 6 && lanes) {
			Txt.actionBar(player, "&7A loaf sits on a sill in the middle of the fire. It smells done.");
			Sfx.burst(level, here.add(level.getRandom().nextInt(7) - 3, 1.5, level.getRandom().nextInt(7) - 3), ParticleTypes.HAPPY_VILLAGER, 5, 0.05);
		}
	}

	private static void sparks(ServerPlayer player, ServerLevel level, boolean lanes) {
		Vec3 here = player.position();
		for (int i = 0; i < (lanes ? 9 : 4); i++) {
			level.sendParticles(player, new DustParticleOptions(i % 3 == 0 ? 0xFFD060 : 0xFF8A2A, 0.9f), false, true, here.x + level.getRandom().nextInt(33) - 16,
				here.y + 1 + level.getRandom().nextInt(7), here.z + level.getRandom().nextInt(33) - 16, 1, 0.1, 0.05, 0.1, 0.0);
		}
	}

	/** Heat: a count of seconds spent in the lanes, which the river, the armour and a drink of cider put out. */
	private static void heat(ServerPlayer player, ServerLevel level, boolean lanes) {
		if (player.isCreative() || player.isSpectator()) {
			HEAT.remove(player.getUUID());
			return;
		}
		int heat = HEAT.getOrDefault(player.getUUID(), 0);
		boolean cool = !lanes || player.isInWater() || Gear.setForm(player, "jetty_jettied") > 0 || player.hasEffect(MobEffects.FIRE_RESISTANCE);
		heat = cool ? Math.max(0, heat - 3) : heat + 1;
		HEAT.put(player.getUUID(), heat);
		if (heat >= 30) {
			Damage.deal(player, null, Hit.trueDamage(Vitals.maxHp(player) * 0.02));
			Sfx.burst(level, player.position().add(0, 1, 0), ParticleTypes.SMOKE, 6, 0.05);
		}
		if (heat == 30 || heat == 60) {
			Txt.actionBar(player, "&6The heat is on you. The river is cool.");
		}
	}

	/** Whatever has lain in a flame for twenty seconds is fired. */
	private void fired(ServerLevel level, ServerPlayer player) {
		for (ItemEntity item : level.getEntitiesOfClass(ItemEntity.class, new AABB(player.blockPosition()).inflate(24))) {
			if (!Flames.is(level, item.blockPosition())) {
				IN_FIRE.remove(item.getId());
				continue;
			}
			int seconds = IN_FIRE.merge(item.getId(), 1, Integer::sum);
			if (seconds < 20) {
				continue;
			}
			IN_FIRE.remove(item.getId());
			ItemStack made = bake(item.getItem());
			if (made != null) {
				item.setItem(made);
				Sfx.burst(level, item.position().add(0, 0.4, 0), ParticleTypes.FLAME, 10, 0.06);
				Acts.sound(level, item.position(), "block.fire.ambient", 1.0, 1.4);
			}
		}
	}

	/** What a stack comes out as, a grade better than a furnace gives, or null when the fire has nothing to do to it. */
	private ItemStack bake(ItemStack stack) {
		Item item = stack.getItem();
		int n = stack.getCount();
		for (Ore ore : ores()) {
			if (ore.rawId().equals(CustomItems.idOf(stack))) {
				ItemStack pure = Loot.resolve(ore.pureId(), n);
				return pure == null ? null : pure;
			}
		}
		if (item == Items.RAW_IRON) {
			return new ItemStack(Items.IRON_INGOT, n * 2);
		} else if (item == Items.RAW_COPPER) {
			return new ItemStack(Items.COPPER_INGOT, n * 2);
		} else if (item == Items.RAW_GOLD) {
			return new ItemStack(Items.GOLD_INGOT, n * 2);
		} else if (item == Items.CLAY_BALL) {
			return new ItemStack(Items.BRICK, n);
		} else if (item == Items.CLAY) {
			return new ItemStack(Items.TERRACOTTA, n);
		} else if (item == Items.SAND) {
			return new ItemStack(Items.GLASS, n);
		} else if (item == Items.WHEAT && n >= 3) {
			return new ItemStack(Items.BREAD, n / 3 * 2);
		} else if (item == Items.POTATO) {
			return new ItemStack(Items.BAKED_POTATO, n);
		} else if (item == Items.BEEF) {
			return new ItemStack(Items.COOKED_BEEF, n);
		} else if (item == Items.PORKCHOP) {
			return new ItemStack(Items.COOKED_PORKCHOP, n);
		} else if (item == Items.CHICKEN) {
			return new ItemStack(Items.COOKED_CHICKEN, n);
		} else if (item == Items.MUTTON) {
			return new ItemStack(Items.COOKED_MUTTON, n);
		} else if (item == Items.COD) {
			return new ItemStack(Items.COOKED_COD, n);
		} else if (item == Items.SALMON) {
			return new ItemStack(Items.COOKED_SALMON, n);
		} else if (stack.isDamageableItem() && stack.getDamageValue() > 0) {
			ItemStack mended = stack.copy();
			mended.setDamageValue(Math.max(0, stack.getDamageValue() - stack.getMaxDamage() / 2));
			return mended;
		}
		return null;
	}

	// what is laid out and what is opened

	/** The first time anyone comes near the baker's counter and the bucket line, the ledger and the cache are put out. */
	private void dress(ServerLevel level, ServerPlayer player, SetPiece c) {
		BlockPos subject = c.zone("subject");
		if (subject != null && near(player, subject, 20)) {
			BlockPos lectern = subject.east();
			if (level.isLoaded(lectern) && !level.getBlockState(lectern).is(Blocks.LECTERN)) {
				level.setBlock(lectern, Blocks.LECTERN.defaultBlockState().setValue(LecternBlock.FACING, net.minecraft.core.Direction.WEST).setValue(LecternBlock.HAS_BOOK, true), Block.UPDATE_ALL);
				if (level.getBlockEntity(lectern) instanceof LecternBlockEntity block) {
					block.setBook(book("The Baker's Ledger", List.of(
						"BAKED, MONDAY. Forty loaves, eleven rolls, one tray of buns. The oven was banked at nine and I swept the floor.",
						"BAKED, TUESDAY. The same. The oven was banked at nine. I would like it written down that it was banked at nine.",
						"The first loaf of the morning was put aside as always, for luck. It has not gone stale. It is on the sill and it is warm.",
						"Whoever reads this: the ember is in the mouth of the oven and it is the only thing in this house that is not on fire. Do not blame it. It was only an ember.")));
				}
				level.setBlock(subject.west(), Blk.of("barrel[facing=up]"), Block.UPDATE_ALL);
				if (level.getBlockEntity(subject.west()) instanceof Container container) {
					SiteLoot.fill(container, "jetty_oven", "jetty_oven", level.getRandom());
				}
			}
		}
		BlockPos post = c.zone("post");
		if (post != null && near(player, post, 14)) {
			BlockPos lectern = post.east();
			if (level.isLoaded(lectern) && !level.getBlockState(lectern).is(Blocks.LECTERN)) {
				level.setBlock(lectern, Blocks.LECTERN.defaultBlockState().setValue(LecternBlock.FACING, net.minecraft.core.Direction.WEST).setValue(LecternBlock.HAS_BOOK, true), Block.UPDATE_ALL);
				if (level.getBlockEntity(lectern) instanceof LecternBlockEntity block) {
					block.setBook(book("The Bucket Line", List.of(
						"BUCKET LINE. From the river steps to the pump in the sixth street, one every two paces. Four hundred and twelve buckets. Four hundred and twelve full.",
						"We stood in a line and we passed them. When the last was passed we turned round and passed them back. It seemed fair to take turns.")));
				}
				level.setBlock(post.east(2), Blk.of("chest[facing=west]"), Block.UPDATE_ALL);
				if (level.getBlockEntity(post.east(2)) instanceof Container container) {
					SiteLoot.fill(container, "jetty_post", "jetty_post", level.getRandom());
				}
			}
		}
	}

	private static boolean near(ServerPlayer player, BlockPos at, int range) {
		return Math.abs(player.getX() - at.getX()) < range && Math.abs(player.getZ() - at.getZ()) < range && Math.abs(player.getY() - at.getY()) < 12;
	}

	private static ItemStack book(String title, List<String> pages) {
		ItemStack stack = new ItemStack(Items.WRITTEN_BOOK);
		List<Filterable<Component>> text = pages.stream().map(page -> Filterable.passThrough((Component) Component.literal(page))).toList();
		stack.set(DataComponents.WRITTEN_BOOK_CONTENT, new WrittenBookContent(Filterable.passThrough(title), "unsigned", 0, text, true));
		return stack;
	}

	/** A barrel, a chest or a lectern in the city gives up what was left in it the first time it is opened. A real flame never lights. */
	private static InteractionResult opened(net.minecraft.world.entity.player.Player player, net.minecraft.world.level.Level world, InteractionHand hand,
		net.minecraft.world.phys.BlockHitResult hit) {
		if (!(world instanceof ServerLevel level) || hand != InteractionHand.MAIN_HAND || !(Copies.of(level) instanceof GreatFire)) {
			return InteractionResult.PASS;
		}
		ItemStack held = player.getItemInHand(hand);
		if (held.is(Items.FLINT_AND_STEEL) || held.is(Items.FIRE_CHARGE)) {
			return InteractionResult.FAIL;
		}
		BlockPos pos = hit.getBlockPos();
		BlockState state = level.getBlockState(pos);
		int hash = Math.floorMod(pos.getX() * 31 + pos.getZ() * 17 + pos.getY(), 1 << 20);
		if (state.is(Blocks.LECTERN) && level.getBlockEntity(pos) instanceof LecternBlockEntity block && block.getBook().isEmpty()) {
			block.setBook(book("A diary", List.of(DIARIES[hash % DIARIES.length])));
			level.setBlock(pos, state.setValue(LecternBlock.HAS_BOOK, true), Block.UPDATE_ALL);
		} else if ((state.is(Blocks.BARREL) || state.is(Blocks.CHEST)) && level.getBlockEntity(pos) instanceof Container container && container.isEmpty()
			&& OPENED.size() < 60000 && OPENED.add(pos.asLong())) {
			SiteLoot.fill(container, "jetty_house", "jetty_house", level.getRandom());
			Txt.actionBar((ServerPlayer) player, "&7" + CONTAINERS[hash % CONTAINERS.length] + ". Somebody packed it in a hurry and then did not hurry.");
		}
		return InteractionResult.PASS;
	}

	// content

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		Flames.block();
		if (!hooked) {
			hooked = true;
			UseBlockCallback.EVENT.register(GreatFire::opened);
		}
		kit.block("jetty_hearthstone", "Hearthstone", 2.6, 0, "Grey rock that has been warm since before the first house. It does not mind being built on.");
		kit.block("jetty_ash", "Soft Ash", 0.6, 0, "Fine grey ash. It holds a footprint and the footprint is warm.");
		kit.block("jetty_clinker", "Clinker", 1.8, 0, "Brick fired too hard and left in the lane. It rings when you drop it.");
		kit.ore("jetty_ovenstone", "Ovenstone", 0, -20, 60, 4, Items.RAW_COPPER, "Red grey rock that sweats a little when you pick it up. It makes a very good oven.");
		kit.ore("jetty_sparkgold", "Sparkgold", 1, -50, 50, 6, Items.RAW_GOLD, "Gold that sparks when it is struck, in flecks that jump from the rock and do not catch anything.");
		kit.ore("jetty_gablecopper", "Gablecopper", 2, -64, 30, 0, Items.RAW_IRON, "Copper in the shape of a pitched roof, in veins that run in pairs.");
		kit.ore("jetty_timberglass", "Timberglass", 3, -64, 10, 2, Items.QUARTZ, "Clear brown glass that was timber once. You can see the grain inside it.");
		kit.part("jetty_cleared_plot", "Cleared Plot", Items.MAP, "A deed for a plot with nothing on it. It was cleared on purpose and the owner was told afterwards.");

		kit.armour("jetty_jettied", "Jettied Frame", new String[] {"Bucket Helm", "Jettied Plate", "Plaster Leggings", "Clogs"}, 0xEDE4CE, 1.0,
				"Black beams over white plaster, each storey of the chest leaning out over the one below. Small flames run along every edge and none of them catches. The helmet is a leather fire bucket put on upside down and a long hook rides on the back.",
				HEALTH, 40, DEFENSE, 20)
			.two("Jettied. +45 Defense and +15 Health.", DEFENSE, 45, HEALTH, 15)
			.four("Nothing catches. You cannot be set alight and the heat of the lanes does not touch you. Standing within four blocks of a flame mends 2% of your health every three seconds.", STRENGTH, 30)
			.always(player -> {
				player.clearFire();
				if (Acts.every(player, "jetty_jettied_mend", 3) && nearFlame(player, 4)) {
					Acts.heal(player, 0.02);
				}
			})
			.on(1, Kit.onHurt("Leans Out", 12, "With the whole set worn, a hit makes the storey lean out. Everything within four blocks is thrown back and cut for 140.", (player, attacker) -> {
				if (Gear.setForm(player, "jetty_jettied") <= 0) {
					return;
				}
				Vec3 at = player.position();
				Gear.nearby(player.level(), at, 4, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 140);
					Acts.pull(player, at, 5, -1.0);
				});
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 4, ParticleTypes.FLAME, 30);
				Acts.sound(player, "block.wood.break", 1.4, 0.6);
			})).make();

		kit.gear("jetty_joist", "Joist", ItemKind.SWORD, false, "A roof joist with an iron edge. It held up a floor for a hundred years and it holds up well in a fight.",
			List.of(Kit.click("Overhang", 55, 9, "The beam swings out in a line eleven blocks long. Everything it crosses is cut for 250 and thrown up.", player -> {
				act.lance(player, 0xB8552A, 11, 3, 250).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						each.setDeltaMovement(each.getDeltaMovement().add(0, 0.6, 0));
						each.needsSync = true;
					}
				});
				Acts.sound(player, "item.trident.throw", 1.2, 0.5);
			})), DAMAGE, 200, STRENGTH, 85, CRIT_DAMAGE, 40, SPEED, 6);
		kit.gear("jetty_hooked_pike", "Hooked Pike", ItemKind.SPEAR, true, "A pike with a hook below the blade, for pulling burning thatch off a roof. The thatch is never burning when it comes down.",
			List.of(Kit.click("Haul", 60, 10, "The hook runs out fourteen blocks. Everything it crosses is cut for 330 and dragged to your feet.", player -> {
				Vec3 to = player.position();
				act.lance(player, 0xE8601C, 14, 2.4, 330).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Vec3 way = to.subtract(each.position());
						each.setDeltaMovement(way.lengthSqr() < 0.1 ? Vec3.ZERO : way.normalize().scale(1.3).add(0, 0.25, 0));
						each.needsSync = true;
					}
				});
				Acts.sound(player, "block.chain.break", 1.2, 0.8);
			})), DAMAGE, 210, STRENGTH, 90, CRIT_CHANCE, 15, SPEED, 8);
		kit.gear("jetty_pull_down_axe", "Pull-Down Axe", ItemKind.AXE, false, "A heavy axe for taking the front off a house. It takes the front off whatever is in front of it.",
			List.of(Kit.onHit("Pull Down", 0, "Every third hit brings the house down. The target is cut for 220 and everything within three blocks of it for 150.", (player, target) -> {
				int n = BREAKS.merge(player.getUUID(), 1, Integer::sum);
				if (n >= 3) {
					BREAKS.put(player.getUUID(), 0);
					act.strike(player, target, 220);
					Gear.nearby(player.level(), target.position(), 3, Gear.enemies(player)).stream().filter(each -> each != target).forEach(each -> act.strike(player, each, 150));
					Sfx.circle(player.level(), target.position().add(0, 0.3, 0), 3, ParticleTypes.CAMPFIRE_COSY_SMOKE, 20);
					Acts.sound(player, "block.wood.break", 1.4, 0.5);
				}
			})), DAMAGE, 205, STRENGTH, 95, DEFENSE, 15);
		kit.gear("jetty_bellows_bow", "Bellows Bow", ItemKind.BOW, false, "A bow strung with leather bellows cord. It blows on a spark until the spark is something else.",
			List.of(Kit.swing("Blow On It", 40, 6, "A spark goes up and comes down where you look, within twenty six blocks. After a moment the ground there, five blocks wide, takes 270 and everything in it glows for four seconds.", player -> {
				Vec3 at = Acts.aim(player, 26);
				act.blast(player, at, 0xFFB030, 5, 20, 270, hit -> hit.forEach(each -> Acts.effect(each, MobEffects.GLOWING, 4, 0)));
				Sfx.line(player.level(), player.getEyePosition(), at.add(0, 10, 0), ParticleTypes.FLAME, 1.0);
				Acts.sound(player, "entity.firework_rocket.launch", 1.2, 0.9);
			})), DAMAGE, 170, STRENGTH, 70, CRIT_CHANCE, 15, CRIT_DAMAGE, 60);
		kit.gear("jetty_hand_pump", "Hand Pump", ItemKind.STAFF, false, "The parish pump, cut down to carry. It throws a jet of river water that is gone before it lands.",
			List.of(Kit.click("Douse", 80, 14, "A cone of water runs nine blocks. Everything in it is cut for two and a half times your hit and slowed for three seconds.", player -> {
				Acts.sweep(player, 0x6AA8D8, 9, 55, 2.5, 1.2).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 60, 60);
					}
				});
				Sfx.circle(player.level(), player.position().add(0, 0.3, 0), 3, ParticleTypes.SPLASH, 20);
				Acts.sound(player, "entity.player.splash", 1.4, 0.8);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "jetty_plasterer_pick", "Plasterer's Pick", "A pick for stripping lath. It strips whatever is behind the lath too.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "jetty_joiner_axe", "Joiner's Axe", "A felling axe for squaring timber. The timber comes out square and slightly warm.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "jetty_ash_shovel", "Ash Shovel", "Square and flat, for clearing a hearth. It has cleared the same hearth for a long time.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "jetty_sill_hoe", "Sill Hoe", "A short sickle for the herbs in a window box. The herbs are in flower and in flames.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "jetty_bucket_rod", "Bucket Rod", "A rod with a leather bucket on a rope for a bob. It fishes for what the buckets missed.", null, INTELLIGENCE, 20);

		kit.charm("jetty_bucket_rope", "Bucket Rope", Items.STRING, "A coil of rope with a small leather bucket on the end. The bucket is wet inside, and has been, for a week.",
			"While you are in water you have 80 more Defense and 40 more Speed.", player -> {
				if (player.isInWater()) {
					act.buff(player, "jetty_bucket_rope", 1.5, DEFENSE, 80, SPEED, 40);
				}
			}, HEALTH, 40, DEFENSE, 10);
		kit.charm("jetty_ember_jar", "Ember Jar", Items.GLASS_BOTTLE, "A jar with one ember in the bottom of it. The ember has not gone out and it has not burnt the jar.",
			"While you are within four blocks of a flame you have 60 more Intelligence and 30 more Strength.", player -> {
				if (nearFlame(player, 4)) {
					act.buff(player, "jetty_ember_jar", 1.5, INTELLIGENCE, 60, STRENGTH, 30);
				}
			}, STRENGTH, 15, INTELLIGENCE, 20);
		kit.food("jetty_sill_loaf", "Sill Loaf", Items.BREAD, "A loaf from a windowsill in the middle of the fire. It is brown on top and warm all the way through.", "Eat",
			"Heals 25% of your health and gives 60 more Strength for 25 seconds.", 40, player -> {
				Acts.heal(player, 0.25);
				act.buff(player, "jetty_sill_loaf", 25, STRENGTH, 60);
			}, "minecraft:wheat", 3);
		kit.food("jetty_quenched_cider", "Quenched Cider", Items.HONEY_BOTTLE, "Cider in a leather mug, kept under the pump. It was cold when it was poured and it is cold now.", "Drink",
			"Heals 10% of your health, puts out the heat of the lanes and gives 70 more Defense for 30 seconds.", 30, player -> {
				Acts.heal(player, 0.10);
				HEAT.put(player.getUUID(), 0);
				act.buff(player, "jetty_quenched_cider", 30, DEFENSE, 70);
			}, "minecraft:apple", 2);
		kit.odd("jetty_fire_hook", "Fire Hook", Items.LEAD, "A hook on a pole, as it hung on the wall of every parish. It was made for pulling a house down so that a fire had nowhere to go.",
			Kit.click("Pull Down", 60, 20, "Pulls down the house you are looking at, within sixteen blocks. It gives up its timbers and what was left in it, and the copy notices you a little sooner.", player -> pullDown(player)));

		creatures(kit);
		site("jetty_pump_house", "The Pump House", 4, "jetty_bucket_hand", "jetty_bucket_hand", "jetty_ember_hound");
		site("jetty_windmill", "The Mill", 3, "jetty_ember_hound", "jetty_bucket_hand", "jetty_bucket_hand");
		site("jetty_hay_barn", "The Hay Barn", 3, "jetty_ember_hound", "jetty_ember_hound", "jetty_bucket_hand");
		kit.loot("jetty_pump_house", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("jetty_quenched_cider", 1, 3, 0.6), Loot.rare("jetty_bucket_rope", 0.02));
		kit.loot("jetty_windmill", Loot.drop("minecraft:wheat", 4, 12, 0.8), Loot.drop("jetty_sill_loaf", 1, 3, 0.6), Loot.rare("jetty_ember_jar", 0.02));
		kit.loot("jetty_hay_barn", Loot.drop("minecraft:hay_block", 2, 6, 0.7), Loot.drop("jetty_sill_loaf", 1, 2, 0.5), Loot.drop("minecraft:string", 2, 6, 0.5));
		kit.loot("jetty_firebreak", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("jetty_quenched_cider", 2, 4, 0.8), Loot.drop("minecraft:charcoal", 4, 10, 0.8));
		kit.loot("jetty_house", Loot.drop("minecraft:bread", 1, 3, 0.5), Loot.drop("minecraft:paper", 1, 4, 0.4), Loot.drop("minecraft:charcoal", 1, 4, 0.4), Loot.drop("minecraft:string", 1, 3, 0.3),
			Loot.drop("jetty_sill_loaf", 1, 1, 0.12), Loot.drop("minecraft:gold_nugget", 1, 4, 0.2), Loot.rare("jetty_quenched_cider", 0.04));
		kit.loot("jetty_oven", Loot.drop("jetty_sill_loaf", 2, 4, 0.9), Loot.drop("minecraft:coal", 2, 6, 0.8), Loot.drop("minecraft:gold_ingot", 1, 3, 0.6));
		kit.loot("jetty_post", Loot.drop("jetty_quenched_cider", 2, 4, 0.9), Loot.drop("minecraft:paper", 3, 8, 0.8), Loot.drop("minecraft:leather", 2, 5, 0.7));
	}

	private static boolean nearFlame(ServerPlayer player, int radius) {
		ServerLevel level = player.level();
		BlockPos at = player.blockPosition();
		BlockPos.MutableBlockPos spot = new BlockPos.MutableBlockPos();
		for (int dx = -radius; dx <= radius; dx++) {
			for (int dz = -radius; dz <= radius; dz++) {
				for (int dy = -1; dy <= 2; dy++) {
					spot.set(at.getX() + dx, at.getY() + dy, at.getZ() + dz);
					if (Flames.is(level.getBlockState(spot))) {
						return true;
					}
				}
			}
		}
		return false;
	}

	/** The house under the crosshair comes down: its timbers and what was in it go to the ground and the copy notices. */
	private static void pullDown(ServerPlayer player) {
		SetPiece c = city;
		ServerLevel level = player.level();
		if (c == null || !(Copies.of(level) instanceof GreatFire)) {
			Txt.actionBar(player, "&7The hook does nothing here. There are no houses.");
			return;
		}
		Vec3 aim = Acts.aim(player, 16);
		int[] house = null;
		BlockPos at = BlockPos.containing(aim.add(player.getLookAngle().scale(0.6)));
		for (int dy = 0; dy <= 6 && house == null; dy++) {
			house = BurningCity.houseAt(at.getX() - c.x, at.getZ() - c.z);
		}
		if (house == null) {
			Txt.actionBar(player, "&7There is no house there to pull down.");
			return;
		}
		int x0 = c.x + house[0], z0 = house[1] + c.z, floor = c.base + house[2];
		if (Math.abs(at.getY() - floor) > 40 || !level.isLoaded(new BlockPos(x0, floor, z0))) {
			return;
		}
		SimpleContainer spill = new SimpleContainer(27);
		SiteLoot.fill(spill, "jetty_house", "jetty_house", level.getRandom());
		int timber = 0;
		BlockPos.MutableBlockPos spot = new BlockPos.MutableBlockPos();
		BlockState air = Blocks.AIR.defaultBlockState();
		for (int y = floor; y <= floor + 34; y++) {
			for (int x = x0; x < x0 + 16; x++) {
				for (int z = z0; z < z0 + 16; z++) {
					spot.set(x, y, z);
					BlockState state = level.getBlockState(spot);
					if (state.isAir()) {
						continue;
					}
					if (level.getBlockEntity(spot) instanceof Container container) {
						for (int i = 0; i < container.getContainerSize(); i++) {
							ItemStack stack = container.getItem(i);
							if (!stack.isEmpty()) {
								spill.addItem(stack.copy());
								container.setItem(i, ItemStack.EMPTY);
							}
						}
					}
					String id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(state.getBlock()).getPath();
					if (id.startsWith("dark_oak") || id.startsWith("spruce")) {
						timber++;
					}
					level.setBlock(spot, air, Block.UPDATE_CLIENTS);
					if (y == floor + 1 && (x + z) % 7 == 0) {
						Sfx.burst(level, Vec3.atCenterOf(spot), ParticleTypes.CAMPFIRE_COSY_SMOKE, 2, 0.05);
					}
				}
			}
		}
		Vec3 middle = new Vec3(x0 + 8, floor + 2, z0 + 8);
		for (int i = 0; i < spill.getContainerSize(); i++) {
			if (!spill.getItem(i).isEmpty()) {
				level.addFreshEntity(new ItemEntity(level, middle.x, middle.y, middle.z, spill.getItem(i).copy()));
			}
		}
		int planks = Math.min(240, timber / 3);
		while (planks > 0) {
			int stack = Math.min(64, planks);
			level.addFreshEntity(new ItemEntity(level, middle.x, middle.y, middle.z, new ItemStack(Items.DARK_OAK_PLANKS, stack)));
			planks -= stack;
		}
		Sfx.burst(level, middle, ParticleTypes.POOF, 40, 0.5);
		Acts.sound(level, middle, "block.wood.break", 3.0, 0.5);
		Acts.sound(level, middle, "block.scaffolding.break", 3.0, 0.5);
		Notice.raise(player, 0.4);
		Txt.actionBar(player, "&7The house comes down. Everything in it is on the ground and the fire has nothing to eat there. Something has taken note.");
	}

	private void creatures(Kit kit) {
		bucketHand = kit.creature(MobType.define("jetty_bucket_hand", EntityTypes.ZOMBIE).name("Bucket Hand").hp(26).speed(0.85).every(100, mob -> {
			// It tips an empty bucket along a line. The blue line is where the water would go. Step off it.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 9 && player.distanceToSqr(mob) < 400) {
				Vec3 from = mob.position(), to = player.position();
				Telegraph.line((ServerLevel) mob.level(), from, to, 1.8, 30, 0x6AA8D8).onFire(() -> {
					if (player.isAlive() && near(from, to, player.position()) <= 1.5) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.05).knockback(0.4));
						Acts.effect(player, MobEffects.SLOWNESS, 2, 1);
					}
				});
				Acts.sound(mob, "item.bucket.empty", 1.2, 0.8);
			}
		}), Look.suit("jetty_bucket_hand").withHead());
		hound = kit.creature(MobType.define("jetty_ember_hound", EntityTypes.WOLF).name("Ember Hound").hp(20).speed(1.1).hunts().every(90, mob -> {
			// It shakes itself and sparks go off round it. The ring is where they land. Stay out of it.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 100) {
				Vec3 at = mob.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 3.2, 28, EMBER).onFire(() -> {
					Sfx.circle((ServerLevel) mob.level(), at.add(0, 0.3, 0), 3.2, ParticleTypes.FLAME, 24);
					if (player.isAlive() && player.position().distanceTo(at) <= 3.2) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0.8));
					}
				});
				Acts.effect(mob, MobEffects.SPEED, 3, 1);
				Acts.sound(mob, "entity.wolf.shake", 1.0, 0.7);
			}
		}), Look.wolf("jetty_ember_hound"));
		MobType warden = kit.creature(MobType.define("jetty_hook_warden", EntityTypes.VINDICATOR).name("Hook Warden").hp(46).speed(1.0).scale(1.1).every(70, mob -> {
			// It throws its hook along a line and hauls in whoever it catches. Step off the line.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 400) {
				Vec3 from = mob.position(), to = player.position();
				Telegraph.line((ServerLevel) mob.level(), from, to, 2.0, 36, 0xC8CED6).onFire(() -> {
					if (player.isAlive() && near(from, to, player.position()) <= 1.6) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.09).knockback(0));
						Vec3 way = mob.position().subtract(player.position());
						player.setDeltaMovement(way.normalize().scale(1.4).add(0, 0.3, 0));
						player.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(player));
					}
				});
				Acts.sound(mob, "block.chain.hit", 1.2, 0.8);
			}
		}), Look.suit("jetty_hook_warden").withHead());
		local(bucketHand, 6);
		local(hound, 4);
		hunter(warden);
		body = kit.creature(CopyBoss.body("jetty_firebreak", "The Firebreak", EntityTypes.ZOMBIE, 2.4), null);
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
		return new Firebreak(this, level, centre, participants);
	}

	/**
	 * The Firebreak: the gap people make when they pull houses down to stop a fire, walking. It is a row of house fronts with nothing in
	 * them. Wherever it goes the houses come down and the fire has nothing to burn. It wants the fire out and the fire is the copy.
	 * It pulls rows down across the floor, hauls one of the fighters in on a hook, cuts the floor into lanes with one gap to stand in,
	 * and after each pull it stands still for a few seconds and takes a great deal. In the second half the fire answers in rings.
	 */
	private static final class Firebreak extends CopyBoss {
		private long pulling;

		Firebreak(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("jetty_bucket_rope", 0.06), rare("jetty_ember_jar", 0.06));
			basicAttack(pct(8), 1.8);
			move(pullDown(), 1.6, 10);
			move(hookHaul(), 1.5, 9);
			move(comb(), 1.8, 14);
			move(circles("Backfire", EMBER, 3.6, 12, null, target -> {
				List<Vec3> spots = new java.util.ArrayList<>(everyone());
				spots.addAll(round(target.position(), 3, 5.0, boss().getRandom().nextDouble() * 6));
				return spots;
			}), 1.4, 8);
			move(flareUp().fromPhase(2), 2.0, 16);
			phase(0.5, () -> {
				say("&6The fire answers. It comes up through the floor.");
				call(hound, 2, 10);
			});
			phase(0.25, () -> {
				say("&6Somebody sets down a bucket, far off. It is full.");
				call(bucketHand, 2, 10);
			});
		}

		@Override
		protected double damageTakenScale() {
			return level().getGameTime() < pulling ? 1.7 : 0.55;
		}

		/** A row of three house fronts falls across the floor in three lanes. The gap between them is safe, and then it stands still to pull. */
		private Move pullDown() {
			return Move.of("Pull Down", (fight, target, windup) -> {
				Vec3 mid = boss().position();
				Vec3 way = target.position().subtract(mid).multiply(1, 0, 1);
				way = way.lengthSqr() < 0.01 ? new Vec3(1, 0, 0) : way.normalize();
				Vec3 side = new Vec3(-way.z, 0, way.x);
				for (int i = -1; i <= 1; i++) {
					Vec3 from = mid.add(side.scale(i * 7.0)), to = from.add(way.scale(24));
					Telegraph mark = Telegraph.line(level(), from, to, 5.0, (int) windup + (i + 1) * 8, 0xE8D8B0);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(15), 1.4, mid);
						Sfx.line(level(), from.add(0, 0.8, 0), to.add(0, 0.8, 0), ParticleTypes.CAMPFIRE_COSY_SMOKE, 1.5);
					});
				}
				pulling = level().getGameTime() + (long) windup + 24 + 20 * 4;
				Acts.sound(boss(), "block.wood.break", 3, 0.5);
			});
		}

		/** A hook flies out to the one it is after. A thin line is drawn first. Whoever is on it is hauled in and cut. */
		private Move hookHaul() {
			return Move.of("Hook Haul", (fight, target, windup) -> {
				Vec3 mid = boss().position(), to = target.position();
				Telegraph mark = Telegraph.line(level(), mid, to, 2.4, (int) windup, 0xC8CED6);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(11), 0.0, mid);
					if (target instanceof ServerPlayer player && near(mid, to, player.position()) <= 2.2) {
						Vec3 way = mid.subtract(player.position());
						player.setDeltaMovement(way.normalize().scale(1.7).add(0, 0.3, 0));
						player.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(player));
					}
				});
				Acts.sound(boss(), "block.chain.hit", 3, 0.6);
			});
		}

		/** The floor is cut into five lanes the length of the place and one is left open. Stand in the one that is not marked. */
		private Move comb() {
			return Move.of("The Gap", (fight, target, windup) -> {
				Vec3 mid = boss().position();
				double turn = boss().getRandom().nextInt(2) * Math.PI / 2;
				Vec3 along = new Vec3(Math.cos(turn), 0, Math.sin(turn)), across = new Vec3(-along.z, 0, along.x);
				int safe = boss().getRandom().nextInt(5);
				for (int i = 0; i < 5; i++) {
					if (i == safe) {
						continue;
					}
					Vec3 centre = mid.add(across.scale((i - 2) * 6.0));
					Vec3 from = centre.subtract(along.scale(24)), to = centre.add(along.scale(24));
					Telegraph mark = Telegraph.line(level(), from, to, 5.6, (int) windup, 0xE8601C);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(17), 1.0, mid);
						Sfx.line(level(), from.add(0, 0.6, 0), to.add(0, 0.6, 0), ParticleTypes.FLAME, 1.4);
					});
				}
				Acts.sound(boss(), "block.fire.ambient", 3, 0.5);
			});
		}

		/** The fire comes up through the floor in two rings. The ground close in and the ground well away are safe. */
		private Move flareUp() {
			return Move.of("Flare Up", (fight, target, windup) -> {
				Vec3 at = boss().position();
				for (int i = 0; i < 2; i++) {
					Telegraph mark = Telegraph.ring(level(), at, 4.5 + i * 9, 9 + i * 9, (int) windup + i * 20, EMBER);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(17), 1.0, at);
						Sfx.circle(level(), at.add(0, 0.3, 0), 9 + 9, ParticleTypes.FLAME, 40);
					});
				}
				Acts.sound(boss(), "block.fire.ambient", 3, 0.4);
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState beam = Blk.of("dark_oak_planks"), post = Blk.of("dark_oak_log"), iron = Blk.of("iron_block"), ash = Blk.of("cc:jetty_ash");
			Body row = Body.on(boss());
			for (int i = -1; i <= 1; i++) {
				double cx = i * 7.5;
				row.block(post, cx - 2.7, 8.5, 0, 0.9f, 17f, 1.2f).block(post, cx + 2.7, 8.5, 0, 0.9f, 17f, 1.2f);
				row.block(beam, cx, 0.4, 0, 6.2f, 0.8f, 1.6f).block(beam, cx, 6.0, 0, 6.8f, 0.8f, 1.6f).block(beam, cx, 11.6, 0, 7.4f, 0.8f, 1.6f).block(beam, cx, 17.2, 0, 8.0f, 0.8f, 1.6f);
			}
			row.block(iron, 11.6, 9.0, 0.6, 0.5f, 18f, 0.5f).block(iron, 12.4, 18.0, 0.6, 2.4f, 0.5f, 0.5f).block(ash, 0, 0.1, 0, 22f, 0.3f, 3f);
			row.start();
			onCleanup(row::stop);
		}
	}
}
