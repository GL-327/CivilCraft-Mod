package com.civilcraft.tutorial;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.core.gui.PagedMenu;
import com.civilcraft.core.guide.Changelog;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;
import net.minecraft.SharedConstants;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.Bootstrap;
import org.junit.jupiter.api.Test;

/** The guide behind the walk: every system of the mod is in it and what it says to type is there to be typed. */
class GuideBookTest {
	private static final Pattern COMMAND = Pattern.compile("(?<![\\w/])/([a-z]+)");

	@Test
	void everySystemHasATopic() {
		for (String id : List.of("menu", "stats", "skills", "orders", "research", "stores", "auction", "bank", "death", "licence", "bounties", "fishing", "pets",
			"friends", "tracer", "labs", "doorways", "copies", "faction", "town", "government", "bedrock", "faults")) {
			assertNotNull(GuideBook.find(id), id);
			assertEquals(id, GuideBook.find(id).id());
		}
		Set<String> ids = new HashSet<>();
		GuideBook.TOPICS.forEach(topic -> assertTrue(ids.add(topic.id()), topic.id()));
	}

	@Test
	void aTopicIsFoundByItsNameToo() {
		assertEquals("licence", GuideBook.find("mining licence").id());
		assertEquals("auction", GuideBook.find("  The Auction ").id());
		assertNull(GuideBook.find("spaceships"));
		assertNull(GuideBook.find("  "));
	}

	/** The guide's topics and the news of the newest version, which are read on the same page. */
	private static List<GuideBook.Topic> pages() {
		List<GuideBook.Topic> all = new ArrayList<>(GuideBook.TOPICS);
		Changelog.reload();
		all.addAll(GuideMenu.news());
		return all;
	}

	@Test
	void theNewsFitsOnOnePage() {
		Changelog.reload();
		int topics = GuideMenu.news().size();
		assertTrue(topics >= 10 && topics <= PagedMenu.PAGE, topics + " topics");
	}

	@Test
	void theGuideFollowsTheWritingRules() {
		for (GuideBook.Topic topic : pages()) {
			Reading.check(topic.title());
			assertTrue(!topic.lines().isEmpty() && topic.lines().size() <= 3, topic.id() + " is a few lines and not a page");
			for (String line : topic.lines()) {
				Reading.check(Words.fill(line, false));
				Reading.check(Words.fill(line, true));
			}
		}
	}

	@Test
	void everyIconIsAnItem() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
		for (GuideBook.Topic topic : pages()) {
			assertTrue(BuiltInRegistries.ITEM.getOptional(Identifier.parse(topic.item())).isPresent(), topic.item());
		}
	}

	/** Every command the walk or the guide tells somebody to type is registered by some class of the mod. */
	@Test
	void everyCommandThatIsNamedExists() throws IOException {
		Set<String> named = new TreeSet<>();
		List<String> read = new ArrayList<>();
		Steps.ALL.forEach(step -> read.add(step.says()));
		for (GuideBook.Topic topic : pages()) {
			read.addAll(topic.lines());
			if (!topic.command().isEmpty()) {
				named.add(topic.command().split(" ")[0]);
			}
		}
		read.add(Lines.issue(true));
		for (String line : read) {
			Matcher matcher = COMMAND.matcher(line);
			while (matcher.find()) {
				named.add(matcher.group(1));
			}
		}
		assertTrue(named.containsAll(List.of("cc", "ah", "bank", "tpa", "f", "vote", "gov", "pets", "guide", "tutorial", "issue")), named.toString());
		List<String> sources = new ArrayList<>();
		try (Stream<Path> files = Files.walk(Path.of("src/main/java"))) {
			for (Path file : files.filter(f -> f.toString().endsWith(".java")).toList()) {
				String source = Files.readString(file, StandardCharsets.UTF_8);
				if (source.contains("CommandRegistrationCallback") || source.contains("CommandDispatcher")) {
					sources.add(source);
				}
			}
		}
		for (String command : named) {
			assertTrue(sources.stream().anyMatch(source -> source.contains("\"" + command + "\"")), "/" + command + " is not registered anywhere");
		}
	}
}
