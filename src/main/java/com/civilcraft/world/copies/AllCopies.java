package com.civilcraft.world.copies;

import com.civilcraft.CivilCraft;
import com.civilcraft.items.CustomItems;
import com.civilcraft.core.Ids;
import com.civilcraft.economy.bazaar.Products;
import com.civilcraft.research.ResearchTree;
import com.civilcraft.world.copies.kinds.AlmostNothing;
import com.civilcraft.world.copies.kinds.Leaflet;
import com.civilcraft.world.copies.kinds.LowTide;
import com.civilcraft.world.copies.kinds.Margin;
import com.civilcraft.world.copies.kinds.Morning;
import com.civilcraft.world.copies.kinds.OneBrick;
import com.civilcraft.world.copies.kinds.OutlookFine;
import com.civilcraft.world.copies.kinds.Pane;
import com.civilcraft.world.copies.kinds.Patchwork;
import com.civilcraft.world.copies.kinds.PleaseHold;
import com.civilcraft.world.copies.kinds.WelcomeTo;
import com.civilcraft.world.copies.kinds.Windowsill;
import com.civilcraft.world.copies.kinds.UnderTheBed;
import com.civilcraft.world.copies.kinds.Spyhole;
import com.civilcraft.world.copies.kinds.Seafront;
import com.civilcraft.world.copies.kinds.Flashbulb;
import com.civilcraft.world.copies.kinds.Numbered;
import com.civilcraft.world.copies.kinds.InsideTheBone;
import com.civilcraft.world.copies.kinds.Idle;
import com.civilcraft.world.copies.kinds.TestCard;
import com.civilcraft.world.copies.kinds.FinalOrder;
import com.civilcraft.world.copies.kinds.Lamplit;
import com.civilcraft.world.copies.kinds.Nightlight;
import com.civilcraft.world.copies.kinds.LongestDay;
import com.civilcraft.world.copies.kinds.Valhalla;
import com.civilcraft.world.copies.kinds.LookingIn;
import com.civilcraft.world.copies.kinds.Drip;
import com.civilcraft.world.copies.kinds.SmilePlease;
import com.civilcraft.world.copies.kinds.Clicker;
import com.civilcraft.world.copies.kinds.Repotted;
import com.civilcraft.world.copies.kinds.FallenOff;
import com.civilcraft.world.copies.kinds.Closedown;
import com.civilcraft.world.copies.kinds.Undersigned;
import com.civilcraft.world.copies.kinds.Unlit;
import com.civilcraft.world.copies.kinds.Between;
import com.civilcraft.world.copies.kinds.Blank;
import com.civilcraft.world.copies.kinds.Bonewood;
import com.civilcraft.world.copies.kinds.Bottom;
import com.civilcraft.world.copies.kinds.ColdFire;
import com.civilcraft.world.copies.kinds.Crossing;
import com.civilcraft.world.copies.kinds.DayBefore;
import com.civilcraft.world.copies.kinds.Doors;
import com.civilcraft.world.copies.kinds.DrySea;
import com.civilcraft.world.copies.kinds.EverySeason;
import com.civilcraft.world.copies.kinds.Fairground;
import com.civilcraft.world.copies.kinds.Faller;
import com.civilcraft.world.copies.kinds.FirstFlight;
import com.civilcraft.world.copies.kinds.Franked;
import com.civilcraft.world.copies.kinds.GreatFire;
import com.civilcraft.world.copies.kinds.GreatPyramid;
import com.civilcraft.world.copies.kinds.HangingGardens;
import com.civilcraft.world.copies.kinds.HangingSea;
import com.civilcraft.world.copies.kinds.Kiln;
import com.civilcraft.world.copies.kinds.LastReading;
import com.civilcraft.world.copies.kinds.Launch;
import com.civilcraft.world.copies.kinds.LeftHand;
import com.civilcraft.world.copies.kinds.Library;
import com.civilcraft.world.copies.kinds.Lung;
import com.civilcraft.world.copies.kinds.Negative;
import com.civilcraft.world.copies.kinds.Nursery;
import com.civilcraft.world.copies.kinds.Orrery;
import com.civilcraft.world.copies.kinds.Overgrowth;
import com.civilcraft.world.copies.kinds.PaperDunes;
import com.civilcraft.world.copies.kinds.Ranks;
import com.civilcraft.world.copies.kinds.RustSea;
import com.civilcraft.world.copies.kinds.Saltglass;
import com.civilcraft.world.copies.kinds.Seam;
import com.civilcraft.world.copies.kinds.StaticCopy;
import com.civilcraft.world.copies.kinds.Steps;
import com.civilcraft.world.copies.kinds.StoppedStorm;
import com.civilcraft.world.copies.kinds.Surface;
import com.civilcraft.world.copies.kinds.TrueNorth;
import com.civilcraft.world.copies.kinds.Twin;
import com.civilcraft.world.copies.kinds.VillageAgain;
import com.civilcraft.world.copies.kinds.Voyage;
import com.civilcraft.world.copies.kinds.WornThrough;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.skills.Skill;
import com.civilcraft.skills.Skills;
import java.util.List;
import net.fabricmc.fabric.api.event.Event;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.loot.v3.LootTableEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.phys.AABB;

/** Puts every copy on the list, registers what they hold and starts everything that runs in them. */
public final class AllCopies {
	private static final Identifier EARLY = Ids.of("copy_ore_early");

	private AllCopies() {
	}

	/** Every copy there is. The order here does not matter: they are put in order by letter and line. */
	static List<Copy> every() {
		return List.of(new Twin(), new LeftHand(), new Overgrowth(), new Steps(), new DrySea(), new EverySeason(),
			new VillageAgain(), new WornThrough(), new Blank(), new Saltglass(), new Lung(), new Kiln(), new HangingSea(), new TrueNorth(),
			new PaperDunes(), new Bonewood(), new Faller(), new ColdFire(), new Fairground(),
			new StoppedStorm(), new Surface(), new Nursery(), new RustSea(), new Negative(), new Orrery(),
			new LastReading(), new StaticCopy(), new Between(), new Seam(), new Doors(), new AlmostNothing(),
			new Morning(), new WelcomeTo(), new LowTide(), new Margin(), new Pane(), new Windowsill(), new OneBrick(), new OutlookFine(),
			new Patchwork(), new PleaseHold(), new Leaflet(),
			new UnderTheBed(), new Spyhole(), new Seafront(), new Flashbulb(), new Numbered(), new InsideTheBone(), new Idle(), new TestCard(), new FinalOrder(), new Lamplit(),
			new Nightlight(), new LookingIn(), new Drip(), new SmilePlease(), new Clicker(), new Repotted(), new FallenOff(), new Closedown(), new Undersigned(), new Unlit(),
			new LongestDay(), new Franked(), new Launch(), new Valhalla(), new HangingGardens(), new Voyage(), new DayBefore(), new Library(), new GreatFire(), new Ranks(), new GreatPyramid(), new Crossing(), new FirstFlight(), new Bottom());
	}

	/** Called with the other item tables, as the game starts. */
	public static void register() {
		Copies.reset();
		Kit.reset();
		Copies.addAll(every());
		for (Copy copy : Copies.ALL) {
			Kit kit = new Kit(copy);
			copy.content(kit);
			kit.file();
		}
		research();
		market();
		Transit.register();
		Fragments.register();
	}

	/** The Copies branch, and the recipes nobody needs research for. */
	private static void research() {
		CopyResearch.register();
		// Refining is what a desk asks for, so it needs no research. The world nobody counted is in nobody's plans either.
		Kit.entries().stream().filter(entry -> entry.ore() || entry.copy().uncounted()).forEach(entry -> ResearchTree.free(entry.id()));
	}

	/** Every copy's ore can be bought and sold. The deeper it is from, the dearer it is and the less of it there is. */
	private static void market() {
		for (Copy copy : Copies.ALL) {
			for (int rank = 0; rank < copy.ores().size(); rank++) {
				String id = copy.ores().get(rank).rawId();
				Products.ore(id, Math.max(10, CustomItems.get(id).sellPrice() * 2), Math.max(4, 160 * Math.pow(0.45, rank) * (1.1 - Math.clamp(copy.depth(), 0, 1))));
			}
		}
	}

	public static void init() {
		Renames.init();
		CopyWorlds.init();
		Finds.init();
		Trips.init();
		Transit.init();
		Gates.init();
		BossPlaces.init();
		Notice.init();
		Packs.init();
		FallenPacks.init();
		CopyStorage.init();
		Runs.init();
		CopiesCommand.init();
		Fragments.init();
		drops();
		UseBlockCallback.EVENT.register((player, level, hand, hit) -> {
			String id = CustomItems.idOf(player.getItemInHand(hand));
			if (id == null || !(level instanceof ServerLevel world) || !(player instanceof ServerPlayer builder) || !CopyBlocks.isGround(id)) {
				return InteractionResult.PASS;
			}
			BlockPos at = world.getBlockState(hit.getBlockPos()).canBeReplaced() ? hit.getBlockPos() : hit.getBlockPos().relative(hit.getDirection());
			if (!world.getBlockState(at).canBeReplaced() || !Protection.allow(builder, Protection.Action.PLACE, at)
				|| !world.getEntitiesOfClass(LivingEntity.class, new AABB(at)).isEmpty()) {
				return InteractionResult.FAIL;
			}
			world.setBlockAndUpdate(at, Blk.of("cc:" + id));
			world.levelEvent(net.minecraft.world.level.block.LevelEvent.PARTICLES_DESTROY_BLOCK, at, net.minecraft.world.level.block.Block.getId(Blk.of("stone")));
			if (!builder.isCreative()) {
				player.getItemInHand(hand).shrink(1);
			}
			return InteractionResult.SUCCESS;
		});
	}

	/** Gives the copies' own blocks their drops. They go in before anything adds fortune or compacts, so they count like any other ore. */
	private static void drops() {
		LootTableEvents.MODIFY_DROPS.addPhaseOrdering(EARLY, Event.DEFAULT_PHASE);
		LootTableEvents.MODIFY_DROPS.register(EARLY, (table, context, drops) -> {
			BlockState state = context.getOptional(LootContextParams.BLOCK_STATE);
			if (state == null) {
				return;
			}
			Copy.Ore ore = CopyBlocks.isOurs(state.getBlock()) ? CopyBlocks.oreOf(state.getBlock()) : DeepOre.at(context.getLevel(), state);
			if (ore == null && !CopyBlocks.isOurs(state.getBlock())) {
				return;
			}
			drops.clear();
			String item = CopyBlocks.itemOf(state.getBlock());
			if (item != null) {
				drops.add(CustomItems.stack(item, 1));
				return;
			}
			ItemStack tool = context.getOptional(LootContextParams.TOOL) instanceof ItemStack stack ? stack : ItemStack.EMPTY;
			if (ore == null || !CopyBlocks.cuts(tool, ore.tier())) {
				return;
			}
			RandomSource random = context.getRandom();
			drops.add(CustomItems.stack(ore.rawId(), 1 + random.nextInt(ore.tier() >= 2 ? 2 : 3)));
			if (context.getOptional(LootContextParams.THIS_ENTITY) instanceof ServerPlayer player) {
				Skills.addXp(player, Skill.MINING, 12 + 18 * ore.tier());
			}
		});
		CivilCraft.LOGGER.info("{} copies can be visited", Copies.ALL.size());
	}
}
