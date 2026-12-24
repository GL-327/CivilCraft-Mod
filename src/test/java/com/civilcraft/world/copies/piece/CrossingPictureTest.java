package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Columns;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import javax.imageio.ImageIO;
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.level.block.state.BlockState;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/**
 * The picture of the great wall that somebody far off is shown. With {@code CIVILCRAFT_WRITE_CROSSING=1} this looks at every block of the wall from
 * the south and writes down what it is and how far back it lies, for {@code tools/crossing_far.py} to paint. Without it, it only makes sure that
 * the sheets the pack has are still the sheets the wall is cut into.
 */
public class CrossingPictureTest {
	/** What is dug out of a column, in the order the painter counts them. */
	static final String[] STUFF = {"stone", "slate", "warm", "rime", "snow_block", "packed_ice", "blue_ice", "firn", "trod", "ice"};

	@BeforeAll
	static void start() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
	}

	static CrossingLand land() {
		return new CrossingLand(1, CrossingLand.ARRIVAL_X, CrossingLand.ARRIVAL_Z, new CrossingLand.Palette(Blk.of("andesite"), Blk.of("deepslate"), Blk.of("granite"), Blk.of("diorite"), Blk.of("white_concrete_powder"), Blk.of("white_concrete"), new BlockState[] {Blk.of("iron_ore"), Blk.of("copper_ore"), Blk.of("lapis_ore"), Blk.of("gold_ore")}));
	}

	private static int kind(BlockState b) {
		String id = b.toString();
		String[] seen = {"andesite", "deepslate", "granite", "diorite", "snow", "packed_ice", "blue_ice", "white_concrete_powder", "white_concrete}", ":ice"};
		for (int i = seen.length - 1; i >= 0; i--) {
			if (id.contains(seen[i])) {
				return i + 1;
			}
		}
		return 5;
	}

	/** Red is what a block is, green is its storey and blue how far back it lies, in blocks from sixty south. */
	public static BufferedImage picture(CrossingLand land) {
		BufferedImage im = new BufferedImage(CrossingWall.EAST - CrossingWall.WEST, CrossingFar.HIGH - CrossingFar.LOW, BufferedImage.TYPE_INT_RGB);
		for (int px = CrossingWall.WEST; px < CrossingWall.EAST; px++) {
			BlockState[][] columns = new BlockState[400][];
			for (int y = CrossingFar.LOW; y < CrossingFar.HIGH; y++) {
				int storey = CrossingFar.storey(px, y);
				if (storey < 0) {
					continue;
				}
				int from = (int) Math.floor(CrossingWall.slice(px).at(y)) + 3;
				for (int pz = from; pz > from - 9; pz--) {
					int i = 60 - pz;
					if (i < 0 || i >= columns.length) {
						continue;
					}
					if (columns[i] == null) {
						columns[i] = Columns.one(land, px + land.x, pz + land.z, -64, 384);
					}
					BlockState b = columns[i][y + 64];
					if (!b.isAir()) {
						im.setRGB(px - CrossingWall.WEST, CrossingFar.HIGH - 1 - y, kind(b) << 16 | storey + 1 << 8 | Math.min(255, i * 255 / 400));
						break;
					}
				}
			}
		}
		// The lamps of the road stand on its outer edge, in front of all that. They are the last thing one sees of it at night.
		for (net.minecraft.core.BlockPos lamp : land.works.lamps()) {
			int storey = lamp.getX() < CrossingWall.WEST || lamp.getX() >= CrossingWall.EAST ? -1 : CrossingFar.storey(lamp.getX(), lamp.getY());
			if (storey >= 0) {
				im.setRGB(lamp.getX() - CrossingWall.WEST, CrossingFar.HIGH - 1 - lamp.getY(), 11 << 16 | storey + 1 << 8 | im.getRGB(lamp.getX() - CrossingWall.WEST, CrossingFar.HIGH - 1 - lamp.getY()) & 255);
			}
		}
		return im;
	}

	/** What the painter has to know about each sheet, a line for each. */
	public static List<String> lines() {
		return CrossingFar.sheets().stream().map(s -> s.number() + " " + s.picture() + " " + s.x0() + " " + s.y0() + " " + s.x1() + " " + s.y1()).toList();
	}

	@Test
	void thePackHasTheSheetsOfThisWall() throws IOException {
		Path tools = Path.of("tools");
		if ("1".equals(System.getenv("CIVILCRAFT_WRITE_CROSSING"))) {
			ImageIO.write(picture(land()), "png", tools.resolve("crossing_wall.png").toFile());
			Files.writeString(tools.resolve("crossing_wall.txt"), String.join("\n", lines()) + "\n");
		}
		List<String> had = Files.readAllLines(tools.resolve("crossing_wall.txt")).stream().filter(line -> !line.isBlank()).toList();
		assertEquals(had, lines(), "the wall has changed: run this with CIVILCRAFT_WRITE_CROSSING=1 and then tools/crossing_far.py");
		for (CrossingFar.Sheet sheet : CrossingFar.sheets()) {
			assertTrue(Files.exists(Path.of("src/main/resources/assets/civilcraft/items/crossing/far_" + sheet.number() + ".json")), "sheet " + sheet.number() + " has no picture");
		}
	}

	@Test
	void whatIsFurtherOffStaysBehind() {
		double last = 0;
		for (double far = 230; far < 2000; far += 7) {
			double drawn = far * CrossingFar.nearer(far, 230);
			assertTrue(drawn >= last || far < 240, "something at " + far + " is drawn at " + drawn);
			assertTrue(drawn <= 230, "the fog takes what is drawn at " + drawn);
			last = drawn;
		}
	}
}
