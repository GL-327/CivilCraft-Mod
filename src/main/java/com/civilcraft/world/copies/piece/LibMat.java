package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import net.minecraft.world.level.block.state.BlockState;

/** The blocks of the Great Library and a pen that lays one column of it from the piece's own ground. */
final class LibMat {
	final BlockState air = Blk.of("air"), water = Blk.of("water");
	/** The copy's own blocks, handed over by the land. */
	final BlockState ashlar, frame, scroll, scrollTag, bale, tile;
	final BlockState sand = Blk.of("sandstone"), smooth = Blk.of("smooth_sandstone"), cut = Blk.of("cut_sandstone"), chis = Blk.of("chiseled_sandstone"),
		smoothSlab = Blk.of("smooth_sandstone_slab[type=bottom]"), cutSlab = Blk.of("cut_sandstone_slab[type=bottom]"), cutSlabTop = Blk.of("cut_sandstone_slab[type=top]"),
		quartz = Blk.of("quartz_block"), smoothQuartz = Blk.of("smooth_quartz"), chisQuartz = Blk.of("chiseled_quartz_block"), pillar = Blk.of("quartz_pillar[axis=y]"),
		quartzSlab = Blk.of("quartz_slab[type=bottom]"), calcite = Blk.of("calcite"), birch = Blk.of("birch_planks"), bamboo = Blk.of("bamboo_planks"),
		mosaic = Blk.of("bamboo_mosaic"), jungle = Blk.of("jungle_planks"), spruce = Blk.of("spruce_planks"), birchLog = Blk.of("stripped_birch_log[axis=y]"),
		birchLogX = Blk.of("stripped_birch_log[axis=x]"), birchLogZ = Blk.of("stripped_birch_log[axis=z]"), birchSlab = Blk.of("birch_slab[type=top]"),
		bambooSlab = Blk.of("bamboo_slab[type=bottom]"), mosaicSlab = Blk.of("bamboo_mosaic_slab[type=top]"), spruceSlab = Blk.of("spruce_slab[type=top]"),
		jungleSlab = Blk.of("jungle_slab[type=bottom]"), jungleTop = Blk.of("jungle_slab[type=top]"), yellow = Blk.of("yellow_terracotta"), white = Blk.of("white_terracotta"),
		lightBlue = Blk.of("light_blue_terracotta"), cyan = Blk.of("cyan_terracotta"), brown = Blk.of("brown_terracotta"), green = Blk.of("green_terracotta"),
		orange = Blk.of("orange_terracotta"), clay = Blk.of("terracotta"), blueGlaze = Blk.of("light_blue_glazed_terracotta"),
		lantern = Blk.of("lantern[hanging=false]"), hung = Blk.of("lantern[hanging=true]"), sea = Blk.of("sea_lantern"), soul = Blk.of("soul_lantern[hanging=true]"),
		chain = Blk.of("iron_chain[axis=y]"), bars = Blk.of("iron_bars"), barsX = Blk.of("iron_bars[east=true,west=true]"), barsZ = Blk.of("iron_bars[north=true,south=true]"),
		glass = Blk.of("glass"), tinted = Blk.of("light_blue_stained_glass"), candle = Blk.of("candle[candles=3,lit=true]"), candle1 = Blk.of("candle[candles=1,lit=true]"),
		bookshelf = Blk.of("bookshelf"), cartography = Blk.of("cartography_table"), barrel = Blk.of("barrel[facing=up]"), cauldron = Blk.of("water_cauldron[level=3]"),
		wallX = Blk.of("sandstone_wall[east=low,west=low,north=none,south=none,up=false]"), wallZ = Blk.of("sandstone_wall[east=none,west=none,north=low,south=low,up=false]"),
		wallPost = Blk.of("sandstone_wall[east=none,west=none,north=none,south=none,up=true]"), fence = Blk.of("birch_fence"), jungleFence = Blk.of("jungle_fence"),
		ladderS = Blk.of("ladder[facing=south]"), ladderN = Blk.of("ladder[facing=north]"), pottedFern = Blk.of("potted_fern"), pottedAzalea = Blk.of("potted_azalea_bush"),
		pottedBamboo = Blk.of("potted_bamboo"), fern = Blk.of("fern"), largeFern = Blk.of("large_fern[half=lower]"), largeFernUp = Blk.of("large_fern[half=upper]"),
		cane = Blk.of("sugar_cane[age=0]"), lily = Blk.of("lily_pad"), moss = Blk.of("moss_block"), mossCarpet = Blk.of("moss_carpet"), coarse = Blk.of("coarse_dirt"),
		podzol = Blk.of("podzol"), dirt = Blk.of("dirt"), grass = Blk.of("grass_block[snowy=false]"), tuft = Blk.of("short_grass"), azalea = Blk.of("azalea"),
		floweringAzalea = Blk.of("flowering_azalea"), azaleaLeaves = Blk.of("azalea_leaves[persistent=true]"), floweringLeaves = Blk.of("flowering_azalea_leaves[persistent=true]"),
		oakLog = Blk.of("oak_log[axis=y]"), oakLeaves = Blk.of("oak_leaves[persistent=true]"), jungleLog = Blk.of("jungle_log[axis=y]"), jungleLeaves = Blk.of("jungle_leaves[persistent=true]"),
		cherryLog = Blk.of("cherry_log[axis=y]"), cherryLeaves = Blk.of("cherry_leaves[persistent=true]"), bambooStalk = Blk.of("bamboo[age=1,leaves=large,stage=0]"),
		cornflower = Blk.of("cornflower"), allium = Blk.of("allium"), poppy = Blk.of("poppy"), dandelion = Blk.of("dandelion"), azureBluet = Blk.of("azure_bluet"),
		tall = Blk.of("tall_grass[half=lower]"), tallUp = Blk.of("tall_grass[half=upper]"), lilac = Blk.of("lilac[half=lower]"), lilacUp = Blk.of("lilac[half=upper]"),
		sunflower = Blk.of("sunflower[half=lower]"), sunflowerUp = Blk.of("sunflower[half=upper]"), sporeBlossom = Blk.of("spore_blossom"), vine = Blk.of("cave_vines_plant[berries=false]"),
		vineEnd = Blk.of("cave_vines[age=10,berries=true]"), dripleaf = Blk.of("small_dripleaf[half=lower,facing=south]"), dripleafUp = Blk.of("small_dripleaf[half=upper,facing=south]"),
		sign = Blk.of("birch_sign[rotation=8]"), lectern = Blk.of("lectern[facing=south]"), lecternN = Blk.of("lectern[facing=north]"), lecternE = Blk.of("lectern[facing=east]"),
		lecternW = Blk.of("lectern[facing=west]"), carpetWhite = Blk.of("white_carpet"), carpetYellow = Blk.of("yellow_carpet"), carpetBlue = Blk.of("light_blue_carpet"),
		carpetGreen = Blk.of("green_carpet"), carpetRed = Blk.of("red_carpet"), carpetBrown = Blk.of("brown_carpet"), gold = Blk.of("gold_block"), copper = Blk.of("cut_copper"),
		waxed = Blk.of("waxed_weathered_cut_copper"), oxidised = Blk.of("waxed_oxidized_cut_copper"), blackConcrete = Blk.of("black_concrete"), gravel = Blk.of("gravel"),
		sandBlock = Blk.of("sand"), smoothBasalt = Blk.of("smooth_basalt"), stone = Blk.of("stone_bricks"), polished = Blk.of("polished_andesite"), honey = Blk.of("honeycomb_block"),
		whiteConcrete = Blk.of("white_concrete"), lightBlueConcrete = Blk.of("light_blue_concrete"), limeConcrete = Blk.of("lime_concrete"), cyanConcrete = Blk.of("cyan_concrete"),
		yellowConcrete = Blk.of("yellow_concrete"), orangeConcrete = Blk.of("orange_concrete"), packedMud = Blk.of("packed_mud"), mudBricks = Blk.of("mud_bricks"),
		sandstoneWall = Blk.of("sandstone_wall[east=none,west=none,north=none,south=none,up=true]"), blueCarpetRunner = Blk.of("blue_carpet"), amethyst = Blk.of("amethyst_block"),
		bubble = Blk.of("tube_coral_block"), seaPickle = Blk.of("sea_pickle[pickles=3,waterlogged=true]"), kelp = Blk.of("kelp_plant"), prism = Blk.of("prismarine_bricks"),
		dark = Blk.of("dark_oak_planks"), darkLog = Blk.of("stripped_dark_oak_log[axis=y]"), darkSlab = Blk.of("dark_oak_slab[type=bottom]"), anvil = Blk.of("lodestone"),
		trapdoor = Blk.of("jungle_trapdoor[half=top,open=false,facing=north]"), bambooTrap = Blk.of("bamboo_trapdoor[half=top,open=false,facing=north]"),
		doorLowerN = Blk.of("birch_door[facing=north,half=lower,hinge=left,open=false]"), doorUpperN = Blk.of("birch_door[facing=north,half=upper,hinge=left,open=false]"),
		doorLowerS = Blk.of("birch_door[facing=south,half=lower,hinge=left,open=false]"), doorUpperS = Blk.of("birch_door[facing=south,half=upper,hinge=left,open=false]"),
		bellE = Blk.of("bell[attachment=ceiling,facing=east]"), hangingSign = Blk.of("birch_hanging_sign[attached=true,rotation=0]");

	LibMat(GreatLibrary.Palette p) {
		this.ashlar = p.ashlar();
		this.frame = p.frame();
		this.scroll = p.scroll();
		this.scrollTag = p.scrollTag();
		this.bale = p.bale();
		this.tile = p.tile();
	}

	BlockState stairs(String kind, String facing, String half) {
		return Blk.of(kind + "_stairs[facing=" + facing + ",half=" + half + ",shape=straight]");
	}

	/** One column of a piece being laid: every height is counted up from the piece's ground. */
	static final class Pen {
		final Column c;
		final int y0;

		Pen(Column c, int y0) {
			this.c = c;
			this.y0 = y0;
		}

		void set(int dy, BlockState s) {
			c.set(y0 + dy, s);
		}

		void fill(int from, int to, BlockState s) {
			c.fill(y0 + from, y0 + to, s);
		}

		BlockState get(int dy) {
			return c.get(y0 + dy);
		}
	}

	static int hash(int a, int b, int c) {
		int x = a * 374761393 + b * 668265263 + c * 1442695041;
		x = (x ^ (x >>> 13)) * 1274126177;
		return x ^ (x >>> 16);
	}

	static int roll(int a, int b, int c, int of) {
		return Math.floorMod(hash(a, b, c), of);
	}
}
