from pathlib import Path
import json
import struct
import zlib
import colorsys

root = Path("NOVA-Visuals")


def write(path, text):
    file = root / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(text.strip() + "\n", encoding="utf-8")
    print("[NOVA] Created:", path)


# ==========================================
# NOVA VISUALS - MINECRAFT 1.21.11 FABRIC
# ==========================================

write("settings.gradle", """
pluginManagement {
    repositories {
        maven {
            url = 'https://maven.fabricmc.net/'
        }
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = 'NOVA-Visuals'
""")

write("gradle.properties", """
org.gradle.jvmargs=-Xmx2G
org.gradle.parallel=true
""")

write("build.gradle", """
plugins {
    id 'fabric-loom' version '1.14-SNAPSHOT'
}

version = '0.1.0'
group = 'dev.nova'

base {
    archivesName = 'nova-visuals'
}

repositories {
    mavenCentral()
}

dependencies {
    minecraft "com.mojang:minecraft:1.21.11"
    mappings loom.officialMojangMappings()

    modImplementation "net.fabricmc:fabric-loader:0.18.4"
    modImplementation "net.fabricmc.fabric-api:fabric-api:0.141.3+1.21.11"
}

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(21)
    }

    withSourcesJar()
}

tasks.withType(JavaCompile).configureEach {
    options.release = 21
    options.encoding = "UTF-8"
}
""")

# ==========================================
# FABRIC MOD INFORMATION
# ==========================================

mod = {
    "schemaVersion": 1,
    "id": "novavisuals",
    "version": "0.1.0",
    "name": "NOVA Visuals",
    "description": "NOVA RGB Visuals for Minecraft",
    "authors": ["NOVA"],
    "license": "MIT",
    "icon": "assets/novavisuals/icon.png",
    "environment": "client",
    "entrypoints": {
        "client": [
            "dev.nova.NovaClient"
        ]
    },
    "depends": {
        "fabricloader": ">=0.18.4",
        "minecraft": "1.21.11",
        "java": ">=21",
        "fabric-api": "*"
    }
}

write(
    "src/main/resources/fabric.mod.json",
    json.dumps(mod, indent=4)
)

# ==========================================
# RGB LOGO GENERATOR
# ==========================================


def chunk(name, data):
    return (
        struct.pack(">I", len(data))
        + name
        + data
        + struct.pack(
            ">I",
            zlib.crc32(name + data) & 0xffffffff
        )
    )


size = 128
pixels = bytearray()

for y in range(size):
    pixels.append(0)

    for x in range(size):

        r, g, b = colorsys.hsv_to_rgb(
            (x + y) / 256,
            0.85,
            1
        )

        logo = (
            (24 <= x <= 39 and 23 <= y <= 104)
            or
            (88 <= x <= 103 and 23 <= y <= 104)
            or
            (
                29 <= x <= 98
                and abs(y - (1.15 * x - 9)) <= 10
            )
        )

        border = (
            x < 4
            or x > 123
            or y < 4
            or y > 123
        )

        if logo or border:
            pixels.extend([
                int(r * 255),
                int(g * 255),
                int(b * 255),
                255
            ])
        else:
            pixels.extend([12, 12, 20, 255])


png = (
    b"\x89PNG\r\n\x1a\n"
    + chunk(
        b"IHDR",
        struct.pack(
            ">IIBBBBB",
            size, size,
            8, 6, 0, 0, 0
        )
    )
    + chunk(
        b"IDAT",
        zlib.compress(bytes(pixels))
    )
    + chunk(b"IEND", b"")
)

icon = (
    root
    / "src/main/resources/assets/novavisuals/icon.png"
)

icon.parent.mkdir(parents=True, exist_ok=True)
icon.write_bytes(png)

# ==========================================
# NOVA CLIENT
# ==========================================

write("src/main/java/dev/nova/NovaClient.java", r"""
package dev.nova;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.event.player.AttackEntityCallback;
import net.fabricmc.loader.api.FabricLoader;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.resources.Identifier;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.EquipmentSlot;

import org.lwjgl.glfw.GLFW;

import java.awt.Color;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Properties;
import java.util.Random;

public class NovaClient implements ClientModInitializer {

    public static final String[] FEATURES = {
        "Hit Particles",
        "Target HUD",
        "Damage Tint",
        "Jump Circles",
        "Trails",
        "Landing Effect",
        "Death Effect",
        "Crosshair",
        "Fireflies",
        "Watermark",
        "ArrayList",
        "Keystrokes",
        "Armor HUD",
        "Potion HUD",
        "Coordinates",
        "Rainbow Border"
    };

    public static final boolean[] enabled =
        new boolean[FEATURES.length];

    public static int rgbSpeed = 5;

    private static final Random random = new Random();

    private static final Path config =
        FabricLoader.getInstance()
            .getConfigDir()
            .resolve("nova-visuals.properties");

    private boolean shiftDown = false;
    private boolean wasGround = false;
    private boolean wasDead = false;
    private boolean initialized = false;

    private static LivingEntity target;
    private static long targetTime;

    public static int rgb(int offset) {

        float hue = (
            (System.currentTimeMillis() % 60000L)
            * rgbSpeed / 15000f
            + offset / 360f
        ) % 1f;

        return Color.HSBtoRGB(
            hue,
            0.82f,
            1.0f
        );
    }

    public static void save() {

        Properties props = new Properties();

        for (int i = 0; i < FEATURES.length; i++) {
            props.setProperty(
                FEATURES[i],
                Boolean.toString(enabled[i])
            );
        }

        props.setProperty(
            "rgbSpeed",
            Integer.toString(rgbSpeed)
        );

        try {
            Files.createDirectories(
                config.getParent()
            );

            try (
                var stream =
                    Files.newOutputStream(config)
            ) {
                props.store(
                    stream,
                    "NOVA Visuals Settings"
                );
            }

        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    private static void load() {

        Properties props = new Properties();

        if (Files.exists(config)) {

            try (
                var stream =
                    Files.newInputStream(config)
            ) {
                props.load(stream);

            } catch (Exception e) {
                e.printStackTrace();
            }
        }

        for (int i = 0; i < FEATURES.length; i++) {

            String defaultValue =
                i == 15 ? "false" : "true";

            enabled[i] = Boolean.parseBoolean(
                props.getProperty(
                    FEATURES[i],
                    defaultValue
                )
            );
        }

        try {

            rgbSpeed = Math.clamp(
                Integer.parseInt(
                    props.getProperty(
                        "rgbSpeed",
                        "5"
                    )
                ),
                1,
                10
            );

        } catch (NumberFormatException e) {
            rgbSpeed = 5;
        }
    }

    @Override
    public void onInitializeClient() {

        load();

        ClientTickEvents.END_CLIENT_TICK.register(
            this::tick
        );

        HudElementRegistry.addLast(
            Identifier.fromNamespaceAndPath(
                "novavisuals",
                "hud"
            ),
            (graphics, delta) -> renderHud(graphics)
        );

        AttackEntityCallback.EVENT.register(
            (player, world, hand, entity, hit) -> {

                Minecraft mc =
                    Minecraft.getInstance();

                if (
                    world != mc.level
                    || player != mc.player
                ) {
                    return InteractionResult.PASS;
                }

                if (
                    entity instanceof LivingEntity living
                ) {

                    target = living;

                    targetTime =
                        System.currentTimeMillis();

                    if (enabled[0]) {

                        burst(
                            living.getX(),
                            living.getY() + 1,
                            living.getZ(),
                            30
                        );
                    }
                }

                return InteractionResult.PASS;
            }
        );

        System.out.println(
            "[NOVA] Visuals initialized!"
        );
    }

    private void tick(Minecraft mc) {

        if (
            mc.player == null
            || mc.level == null
        ) {
            target = null;
            initialized = false;
            wasGround = false;
            wasDead = false;
            return;
        }

        boolean pressed = GLFW.glfwGetKey(
            mc.getWindow().handle(),
            GLFW.GLFW_KEY_RIGHT_SHIFT
        ) == GLFW.GLFW_PRESS;

        if (pressed && !shiftDown) {

            if (mc.screen == null) {
                mc.setScreen(new NovaScreen());

            } else if (
                mc.screen instanceof NovaScreen
            ) {
                save();
                mc.setScreen(null);
            }
        }

        shiftDown = pressed;

        var p = mc.player;

        if (!initialized) {
            wasGround = p.onGround();
            wasDead = p.isDeadOrDying();
            initialized = true;
        }

        // JUMP CIRCLES

        if (
            enabled[3]
            && wasGround
            && !p.onGround()
            && p.getDeltaMovement().y > 0.1
        ) {

            circle(
                p.getX(),
                p.getY() - 0.1,
                p.getZ(),
                0.95,
                64
            );
        }

        // TRAILS

        if (
            enabled[4]
            && p.getDeltaMovement()
                .horizontalDistanceSqr() > 0.002
        ) {

            for (int i = 0; i < 3; i++) {

                particle(
                    p.getX()
                        + random.nextGaussian() * 0.12,
                    p.getY() + 0.15,
                    p.getZ()
                        + random.nextGaussian() * 0.12,
                    i * 30,
                    0.85f
                );
            }
        }

        // LANDING EFFECT

        if (
            enabled[5]
            && !wasGround
            && p.onGround()
        ) {

            circle(
                p.getX(),
                p.getY() + 0.05,
                p.getZ(),
                1.15,
                48
            );
        }

        // DEATH EFFECT

        if (
            enabled[6]
            && p.isDeadOrDying()
            && !wasDead
        ) {

            burst(
                p.getX(),
                p.getY() + 0.8,
                p.getZ(),
                100
            );
        }

        // FIREFLIES

        if (
            enabled[8]
            && p.tickCount % 3 == 0
        ) {

            particle(
                p.getX()
                    + random.nextDouble() * 8 - 4,
                p.getY()
                    + random.nextDouble() * 3,
                p.getZ()
                    + random.nextDouble() * 8 - 4,
                random.nextInt(360),
                0.7f
            );
        }

        wasGround = p.onGround();
        wasDead = p.isDeadOrDying();
    }

    private static void circle(
        double x,
        double y,
        double z,
        double radius,
        int count
    ) {

        for (int i = 0; i < count; i++) {

            double angle =
                i * Math.PI * 2 / count;

            particle(
                x + Math.cos(angle) * radius,
                y,
                z + Math.sin(angle) * radius,
                i * 360 / count,
                0.95f
            );
        }
    }

    private static void particle(
        double x,
        double y,
        double z,
        int offset,
        float size
    ) {

        var level =
            Minecraft.getInstance().level;

        if (level == null) return;

        level.addParticle(
            new DustParticleOptions(
                rgb(offset) & 0xFFFFFF,
                size
            ),
            x, y, z,
            0, 0.01, 0
        );
    }

    private static void burst(
        double x,
        double y,
        double z,
        int count
    ) {

        for (int i = 0; i < count; i++) {

            particle(
                x + random.nextGaussian() * 0.5,
                y + random.nextGaussian() * 0.5,
                z + random.nextGaussian() * 0.5,
                random.nextInt(360),
                1.1f
            );
        }
    }

    private static void renderHud(
        GuiGraphics g
    ) {

        Minecraft mc =
            Minecraft.getInstance();

        if (
            mc.player == null
            || mc.options.hideGui
            || mc.screen instanceof NovaScreen
        ) return;

        var p = mc.player;

        int w = mc.getWindow()
            .getGuiScaledWidth();

        int h = mc.getWindow()
            .getGuiScaledHeight();

        // DAMAGE TINT

        if (
            enabled[2]
            && p.hurtTime > 0
        ) {

            int alpha =
                Math.min(90, p.hurtTime * 8);

            g.fill(
                0, 0,
                w, h,
                (alpha << 24) | 0xFF2050
            );
        }

        // WATERMARK

        if (enabled[9]) {

            String text =
                "NOVA  |  "
                + mc.getFps()
                + " FPS";

            int boxWidth =
                mc.font.width(text) + 16;

            g.fill(
                6, 6,
                6 + boxWidth, 26,
                0xD010101A
            );

            for (int i = 0; i < boxWidth; i++) {

                g.fill(
                    6 + i, 6,
                    7 + i, 8,
                    rgb(i * 2)
                );
            }

            g.drawString(
                mc.font,
                text,
                14, 12,
                rgb(0)
            );
        }

        // COORDINATES

        if (enabled[14]) {

            String xyz = String.format(
                "XYZ  %.1f  %.1f  %.1f",
                p.getX(),
                p.getY(),
                p.getZ()
            );

            g.drawString(
                mc.font,
                xyz,
                8,
                h - 18,
                rgb(70)
            );
        }

        // ARRAYLIST

        if (enabled[10]) {

            int y = 6;

            for (
                int i = 0;
                i < FEATURES.length;
                i++
            ) {

                if (!enabled[i]) continue;

                String text = FEATURES[i];

                int x =
                    w - mc.font.width(text) - 12;

                g.fill(
                    x - 5, y - 2,
                    w - 4, y + 10,
                    0xB010101A
                );

                g.fill(
                    w - 4, y - 2,
                    w - 2, y + 10,
                    rgb(i * 18)
                );

                g.drawString(
                    mc.font,
                    text,
                    x, y,
                    rgb(i * 18)
                );

                y += 13;

                if (y > h - 12) break;
            }
        }

        // KEYSTROKES

        if (enabled[11]) {

            key(
                g, "W", 27, 39,
                mc.options.keyUp.isDown()
            );

            key(
                g, "A", 7, 59,
                mc.options.keyLeft.isDown()
            );

            key(
                g, "S", 27, 59,
                mc.options.keyDown.isDown()
            );

            key(
                g, "D", 47, 59,
                mc.options.keyRight.isDown()
            );
        }

        // ARMOR HUD

        if (enabled[12]) {

            EquipmentSlot[] slots = {
                EquipmentSlot.HEAD,
                EquipmentSlot.CHEST,
                EquipmentSlot.LEGS,
                EquipmentSlot.FEET
            };

            int x = w / 2 - 40;

            for (EquipmentSlot slot : slots) {

                var item = p.getItemBySlot(slot);

                if (!item.isEmpty()) {

                    g.renderItem(
                        item,
                        x,
                        h - 65
                    );
                }

                x += 20;
            }
        }

        // POTION HUD

        if (enabled[13]) {

            int y = 88;

            for (
                var effect : p.getActiveEffects()
            ) {

                String name =
                    effect.getEffect().value().getDisplayName()
                        .getString();

                String duration =
                    effect.getDuration() < 0
                    ? "INF"
                    : effect.getDuration() / 20
                        + "s";

                g.drawString(
                    mc.font,
                    name + " " + duration,
                    8, y,
                    rgb(y)
                );

                y += 12;
            }
        }

        // RGB CROSSHAIR OVERLAY

        if (enabled[7]) {

            int x = w / 2;
            int y = h / 2;
            int color = rgb(0);

            g.fill(
                x - 7, y,
                x - 2, y + 1,
                color
            );

            g.fill(
                x + 2, y,
                x + 8, y + 1,
                color
            );

            g.fill(
                x, y - 7,
                x + 1, y - 2,
                color
            );

            g.fill(
                x, y + 2,
                x + 1, y + 8,
                color
            );
        }

        // TARGET HUD

        if (
            enabled[1]
            && target != null
            && !target.isRemoved()
            && target.level() == mc.level
            && System.currentTimeMillis()
                - targetTime < 4000
        ) {

            int x = w / 2 + 18;
            int y = h / 2 + 24;

            float hp = target.getHealth();

            float max = Math.max(
                1f,
                target.getMaxHealth()
            );

            int bar = (int) (
                112
                * Math.clamp(
                    hp / max,
                    0f, 1f
                )
            );

            g.fill(
                x, y,
                x + 124, y + 38,
                0xE010101A
            );

            g.fill(
                x, y,
                x + 124, y + 2,
                rgb(0)
            );

            g.drawString(
                mc.font,
                target.getName().getString(),
                x + 6, y + 5,
                rgb(0)
            );

            g.drawString(
                mc.font,
                String.format("%.1f HP", hp),
                x + 6, y + 16,
                0xFFFFFFFF
            );

            g.fill(
                x + 6, y + 29,
                x + 118, y + 33,
                0xFF30303A
            );

            g.fill(
                x + 6, y + 29,
                x + 6 + bar, y + 33,
                rgb(100)
            );
        }

        // RAINBOW SCREEN BORDER

        if (enabled[15]) {

            g.fill(
                0, 0,
                w, 2,
                rgb(0)
            );

            g.fill(
                0, h - 2,
                w, h,
                rgb(90)
            );

            g.fill(
                0, 0,
                2, h,
                rgb(180)
            );

            g.fill(
                w - 2, 0,
                w, h,
                rgb(270)
            );
        }
    }

    private static void key(
        GuiGraphics g,
        String text,
        int x,
        int y,
        boolean pressed
    ) {

        var font =
            Minecraft.getInstance().font;

        g.fill(
            x, y,
            x + 18, y + 18,
            pressed
                ? rgb(0)
                : 0xC0151520
        );

        g.drawCenteredString(
            font,
            text,
            x + 9,
            y + 5,
            0xFFFFFFFF
        );
    }
}
""")

# ==========================================
# NOVA CLICK GUI
# ==========================================

write("src/main/java/dev/nova/NovaScreen.java", r"""
package dev.nova;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;

public class NovaScreen extends Screen {

    private int category = 0;

    private static final String[] CATEGORIES = {
        "Combat",
        "Movement",
        "Player",
        "Render",
        "World",
        "HUD",
        "Cosmetics",
        "Settings"
    };

    private static final int[][] MODULES = {
        {0, 1, 2},
        {3, 4, 5},
        {6},
        {7, 15},
        {8},
        {9, 10, 11, 12, 13, 14},
        {},
        {}
    };

    public NovaScreen() {

        super(
            Component.literal("NOVA Visuals")
        );
    }

    private int left() {
        return width / 2 - 154;
    }

    private int top() {
        return height / 2 - 111;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void render(
        GuiGraphics g,
        int mouseX,
        int mouseY,
        float delta
    ) {

        int x = left();
        int y = top();

        // BACKGROUND

        g.fill(
            0, 0,
            width, height,
            0x88000000
        );

        // SHADOW

        g.fill(
            x - 3, y - 3,
            x + 311, y + 225,
            0x55000000
        );

        // MAIN PANEL

        g.fill(
            x, y,
            x + 308, y + 222,
            0xFA101018
        );

        // SIDEBAR

        g.fill(
            x, y + 30,
            x + 92, y + 222,
            0xFF15151F
        );

        // HEADER

        g.fill(
            x, y + 2,
            x + 308, y + 29,
            0xFF191925
        );

        // RAINBOW STRIP

        for (int i = 0; i < 308; i++) {

            g.fill(
                x + i, y,
                x + i + 1, y + 2,
                NovaClient.rgb(i)
            );
        }

        // LOGO

        g.drawString(
            font,
            "N O V A",
            x + 12,
            y + 11,
            NovaClient.rgb(0)
        );

        g.drawString(
            font,
            "VISUALS",
            x + 73,
            y + 11,
            0xFFF0F0FF
        );

        g.drawString(
            font,
            "ALPHA",
            x + 261,
            y + 11,
            NovaClient.rgb(100)
        );

        // CATEGORY LIST

        for (
            int i = 0;
            i < CATEGORIES.length;
            i++
        ) {

            int cy = y + 35 + i * 21;

            boolean hover =
                mouseX >= x + 5
                && mouseX <= x + 87
                && mouseY >= cy
                && mouseY <= cy + 18;

            int background =
                category == i
                    ? 0xFF303044
                    : hover
                        ? 0xFF252536
                        : 0xFF15151F;

            g.fill(
                x + 5, cy,
                x + 87, cy + 18,
                background
            );

            if (category == i) {

                g.fill(
                    x + 5, cy,
                    x + 8, cy + 18,
                    NovaClient.rgb(i * 30)
                );
            }

            g.drawString(
                font,
                CATEGORIES[i],
                x + 14,
                cy + 5,
                category == i
                    ? NovaClient.rgb(i * 30)
                    : 0xFFBBBBCC
            );
        }

        // FOOTER

        g.drawString(
            font,
            "RSHIFT",
            x + 13,
            y + 207,
            NovaClient.rgb(140)
        );

        // CATEGORY TITLE

        g.drawString(
            font,
            CATEGORIES[category],
            x + 102,
            y + 38,
            NovaClient.rgb(0)
        );

        g.fill(
            x + 102,
            y + 50,
            x + 299,
            y + 51,
            0xFF303040
        );

        // SETTINGS

        if (category == 7) {

            g.drawString(
                font,
                "RGB Speed",
                x + 104,
                y + 65,
                0xFFFFFFFF
            );

            for (int i = 0; i < 10; i++) {

                int bx = x + 104 + i * 18;

                g.fill(
                    bx,
                    y + 82,
                    bx + 15,
                    y + 96,
                    i < NovaClient.rgbSpeed
                        ? NovaClient.rgb(i * 30)
                        : 0xFF303040
                );
            }

            g.drawString(
                font,
                "Speed: " + NovaClient.rgbSpeed,
                x + 104,
                y + 107,
                NovaClient.rgb(0)
            );

            g.drawString(
                font,
                "Auto Save: ON",
                x + 104,
                y + 130,
                0xFF55FF88
            );

            g.drawString(
                font,
                "Menu: Right Shift",
                x + 104,
                y + 150,
                0xFFBBBBCC
            );

            g.drawString(
                font,
                "NOVA Visuals 0.1.0",
                x + 104,
                y + 180,
                NovaClient.rgb(180)
            );

            return;
        }

        // COSMETICS PLACEHOLDER

        if (category == 6) {

            g.drawString(
                font,
                "Coming soon",
                x + 105,
                y + 70,
                NovaClient.rgb(0)
            );

            g.drawString(
                font,
                "Wings / Cape / Halo",
                x + 105,
                y + 90,
                0xFF9999AA
            );

            return;
        }

        // MODULE LIST

        int[] modules = MODULES[category];

        for (
            int row = 0;
            row < modules.length;
            row++
        ) {

            int i = modules[row];

            int ry = y + 57 + row * 24;

            boolean hover =
                mouseX >= x + 100
                && mouseX <= x + 299
                && mouseY >= ry
                && mouseY <= ry + 20;

            g.fill(
                x + 100, ry,
                x + 299, ry + 20,
                hover
                    ? 0xFF303045
                    : 0xFF1D1D2B
            );

            boolean state =
                NovaClient.enabled[i];

            g.drawString(
                font,
                NovaClient.FEATURES[i],
                x + 107,
                ry + 6,
                state
                    ? 0xFFFFFFFF
                    : 0xFF9999AA
            );

            int color = state
                ? NovaClient.rgb(i * 25)
                : 0xFF444453;

            // TOGGLE

            g.fill(
                x + 267,
                ry + 5,
                x + 292,
                ry + 15,
                color
            );

            int knob = state
                ? x + 283
                : x + 269;

            g.fill(
                knob,
                ry + 6,
                knob + 7,
                ry + 14,
                0xFFFFFFFF
            );
        }

        g.drawString(
            font,
            "NOVA / 1.21.11",
            x + 211,
            y + 207,
            0xFF777788
        );
    }

    @Override
    public boolean mouseClicked(
        MouseButtonEvent event,
        boolean doubleClick
    ) {

        if (event.button() != 0) {
            return false;
        }

        double mx = event.x();
        double my = event.y();

        int x = left();
        int y = top();

        // SELECT CATEGORY

        for (
            int i = 0;
            i < CATEGORIES.length;
            i++
        ) {

            int cy = y + 35 + i * 21;

            if (
                mx >= x + 5
                && mx <= x + 87
                && my >= cy
                && my <= cy + 18
            ) {

                category = i;
                return true;
            }
        }

        // RGB SETTINGS

        if (category == 7) {

            for (int i = 0; i < 10; i++) {

                int bx = x + 104 + i * 18;

                if (
                    mx >= bx
                    && mx <= bx + 15
                    && my >= y + 82
                    && my <= y + 96
                ) {

                    NovaClient.rgbSpeed = i + 1;

                    NovaClient.save();

                    return true;
                }
            }

            return false;
        }

        // ENABLE OR DISABLE MODULE

        int[] modules = MODULES[category];

        for (
            int row = 0;
            row < modules.length;
            row++
        ) {

            int i = modules[row];

            int ry = y + 57 + row * 24;

            if (
                mx >= x + 100
                && mx <= x + 299
                && my >= ry
                && my <= ry + 20
            ) {

                NovaClient.enabled[i] =
                    !NovaClient.enabled[i];

                NovaClient.save();

                return true;
            }
        }

        return false;
    }

    @Override
    public void onClose() {

        NovaClient.save();

        super.onClose();
    }
}
""")

# ==========================================
# FINISH PROJECT GENERATION
# ==========================================

print("")
print("===================================")
print("       NOVA VISUALS 0.1.0")
print("===================================")
print("Minecraft: 1.21.11")
print("Loader: Fabric")
print("Java: 21")
print("Categories: 8")
print("Features: 16")
print("Project generated successfully!")
print("===================================")
