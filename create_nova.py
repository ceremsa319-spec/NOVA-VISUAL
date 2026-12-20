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

# ==========================================
# NOVA VISUALS 0.2.0
# CUSTOMIZATION UPDATE
# ADD THIS AFTER THE ORIGINAL GENERATOR
# ==========================================

import re

print("[NOVA] Installing customization update...")

java_dir = root / "src/main/java/dev/nova"

# ==========================================
# COLOR AND SETTINGS SYSTEM
# ==========================================

write("src/main/java/dev/nova/NovaStyle.java", r"""
package dev.nova;

import java.awt.Color;
import java.util.Properties;

public class NovaStyle {

    public static final String[] GROUPS = {
        "Client",
        "Visuals",
        "HUD",
        "Particles"
    };

    public static final int[] GROUP = {
        3, 2, 3, 1,
        1, 1, 3, 2,
        3, 2, 2, 2,
        2, 2, 2, 2
    };

    public static final int[] PRESETS = {
        0xFFFFFF,
        0xAAAAAA,
        0xFF4040,
        0xFF8800,
        0xFFD700,
        0x45FF80,
        0x35DDFF,
        0x4488FF,
        0xA855FF,
        0xFF65B5
    };

    public static final String[] PARAMS = {
        "Amount",
        "Duration (sec)",
        "Intensity",
        "Radius x10",
        "Amount",
        "Radius x10",
        "Amount",
        "Size",
        "Tick delay",
        "Position X",
        "Line spacing",
        "Position Y",
        "Bottom offset",
        "Position Y",
        "Bottom offset",
        "Thickness"
    };

    public static final int[] MIN = {
        1, 1, 1, 3,
        1, 3, 5, 3,
        1, 2, 10, 5,
        20, 5, 10, 1
    };

    public static final int[] MAX = {
        100, 15, 20, 30,
        12, 30, 200, 20,
        20, 150, 25, 180,
        150, 180, 150, 8
    };

    public static final int[] DEFAULTS = {
        30, 4, 8, 10,
        3, 12, 100, 7,
        3, 6, 13, 39,
        65, 88, 18, 2
    };

    public static int[] values =
        DEFAULTS.clone();

    public static int[] colors =
        new int[20];

    public static boolean[] rainbow =
        new boolean[20];

    public static boolean[] custom =
        new boolean[16];

    static {
        reset();
    }

    public static void reset() {

        values = DEFAULTS.clone();

        for (int i = 0; i < colors.length; i++) {
            colors[i] = 0xFFFFFF;
            rainbow[i] = false;
        }

        for (int i = 0; i < custom.length; i++) {
            custom[i] = false;
        }
    }

    public static int get(int id) {
        return values[id];
    }

    public static int source(int feature) {

        if (custom[feature]) {
            return feature + 4;
        }

        return GROUP[feature];
    }

    public static int color(
        int index,
        int offset
    ) {

        if (rainbow[index]) {

            float hue = (
                System.currentTimeMillis()
                % 60000L
            ) * NovaClient.rgbSpeed
                / 15000f;

            hue += offset / 360f;

            return Color.HSBtoRGB(
                hue % 1f,
                0.8f,
                1f
            );
        }

        return 0xFF000000 | colors[index];
    }

    public static int feature(
        int id,
        int offset
    ) {

        return color(
            source(id),
            offset
        );
    }

    public static int ui(int offset) {
        return color(0, offset);
    }

    private static int readInt(
        Properties p,
        String key,
        int fallback
    ) {

        try {

            return Integer.parseInt(
                p.getProperty(
                    key,
                    Integer.toString(fallback)
                )
            );

        } catch (Exception e) {
            return fallback;
        }
    }

    public static void load(Properties p) {

        for (int i = 0; i < 20; i++) {

            colors[i] = readInt(
                p,
                "color." + i,
                0xFFFFFF
            ) & 0xFFFFFF;

            rainbow[i] =
                Boolean.parseBoolean(
                    p.getProperty(
                        "rainbow." + i,
                        "false"
                    )
                );
        }

        for (int i = 0; i < 16; i++) {

            custom[i] =
                Boolean.parseBoolean(
                    p.getProperty(
                        "custom." + i,
                        "false"
                    )
                );

            values[i] = Math.clamp(
                readInt(
                    p,
                    "value." + i,
                    DEFAULTS[i]
                ),
                MIN[i],
                MAX[i]
            );
        }
    }

    public static void save(Properties p) {

        for (int i = 0; i < 20; i++) {

            p.setProperty(
                "color." + i,
                Integer.toString(colors[i])
            );

            p.setProperty(
                "rainbow." + i,
                Boolean.toString(rainbow[i])
            );
        }

        for (int i = 0; i < 16; i++) {

            p.setProperty(
                "custom." + i,
                Boolean.toString(custom[i])
            );

            p.setProperty(
                "value." + i,
                Integer.toString(values[i])
            );
        }
    }
}
""")

# ==========================================
# UPDATE EXISTING CLIENT
# ==========================================

client_file = java_dir / "NovaClient.java"

client = client_file.read_text(
    encoding="utf-8"
)


def replace_once(old, new):
    global client

    if old not in client:
        raise RuntimeError(
            "NOVA update: cannot find: "
            + old[:100]
        )

    client = client.replace(old, new, 1)


# Save settings

replace_once(
    "props.store(",
    "NovaStyle.save(props);\n"
    "                props.store("
)

# Load settings

replace_once(
    "props.load(stream);",
    "props.load(stream);\n"
    "                NovaStyle.load(props);"
)

# Correct potion effect name if needed

client = client.replace(
    "effect.getDisplayName()",
    "effect.getEffect().value().getDisplayName()"
)

# Feature-specific parameters

replace_once(
    "living.getZ(),\n                            30",
    "living.getZ(),\n"
    "                            NovaStyle.get(0), 0"
)

replace_once(
    "0.95,\n                64",
    "NovaStyle.get(3) / 10.0,\n"
    "                64, 3"
)

replace_once(
    "1.15,\n                48",
    "NovaStyle.get(5) / 10.0,\n"
    "                48, 5"
)

replace_once(
    "p.getZ(),\n                100",
    "p.getZ(),\n"
    "                NovaStyle.get(6), 6"
)

replace_once(
    "i < 3; i++",
    "i < NovaStyle.get(4); i++"
)

replace_once(
    "p.tickCount % 3 == 0",
    "p.tickCount % NovaStyle.get(8) == 0"
)

# Add color IDs to particle functions

replace_once(
    "double radius,\n        int count",
    "double radius,\n"
    "        int count,\n"
    "        int feature"
)

replace_once(
    "double z,\n        int count",
    "double z,\n"
    "        int count,\n"
    "        int feature"
)

replace_once(
    "int offset,\n        float size",
    "int offset,\n"
    "        float size,\n"
    "        int feature"
)

replace_once(
    "rgb(offset) & 0xFFFFFF",
    "NovaStyle.feature(feature, offset) & 0xFFFFFF"
)

replace_once(
    "0.85f\n",
    "0.85f, 4\n"
)

replace_once(
    "0.7f\n",
    "0.7f, 8\n"
)

replace_once(
    "0.95f\n",
    "0.95f, feature\n"
)

replace_once(
    "1.1f\n",
    "1.1f, feature\n"
)

# ==========================================
# NEW CUSTOMIZABLE HUD
# ==========================================

hud_start = client.index(
    "private static void renderHud("
)

client = client[:hud_start] + r"""
private static void renderHud(GuiGraphics g) {

        Minecraft mc = Minecraft.getInstance();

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

        if (enabled[2] && p.hurtTime > 0) {

            int alpha = Math.min(
                180,
                p.hurtTime * NovaStyle.get(2)
            );

            int color =
                NovaStyle.feature(2, 0);

            g.fill(
                0, 0, w, h,
                (alpha << 24)
                | (color & 0xFFFFFF)
            );
        }

        // WATERMARK

        if (enabled[9]) {

            String text =
                "NOVA  |  " + mc.getFps() + " FPS";

            int x = NovaStyle.get(9);

            int width =
                mc.font.width(text) + 16;

            g.fill(
                x, 6,
                x + width, 26,
                0xD0101014
            );

            for (int i = 0; i < width; i++) {

                g.fill(
                    x + i, 6,
                    x + i + 1, 8,
                    NovaStyle.feature(9, i * 2)
                );
            }

            g.drawString(
                mc.font,
                text,
                x + 8, 12,
                NovaStyle.feature(9, 0)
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
                h - NovaStyle.get(14),
                NovaStyle.feature(14, 0)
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

                int color =
                    NovaStyle.feature(10, i * 20);

                g.fill(
                    x - 5, y - 2,
                    w - 4, y + 10,
                    0xB0101014
                );

                g.fill(
                    w - 4, y - 2,
                    w - 2, y + 10,
                    color
                );

                g.drawString(
                    mc.font,
                    text,
                    x, y,
                    color
                );

                y += NovaStyle.get(10);

                if (y > h - 12) break;
            }
        }

        // KEYSTROKES

        if (enabled[11]) {

            int y = NovaStyle.get(11);

            key(
                g, "W", 27, y,
                mc.options.keyUp.isDown()
            );

            key(
                g, "A", 7, y + 20,
                mc.options.keyLeft.isDown()
            );

            key(
                g, "S", 27, y + 20,
                mc.options.keyDown.isDown()
            );

            key(
                g, "D", 47, y + 20,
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

            int y = h - NovaStyle.get(12);

            for (EquipmentSlot slot : slots) {

                var item =
                    p.getItemBySlot(slot);

                if (!item.isEmpty()) {

                    int c =
                        NovaStyle.feature(12, x);

                    g.fill(
                        x - 1, y - 1,
                        x + 17, y + 17,
                        0x40000000
                        | (c & 0xFFFFFF)
                    );

                    g.fill(
                        x - 1, y + 17,
                        x + 17, y + 18,
                        c
                    );

                    g.renderItem(item, x, y);
                }

                x += 20;
            }
        }

        // POTION HUD

        if (enabled[13]) {

            int y = NovaStyle.get(13);

            for (
                var effect : p.getActiveEffects()
            ) {

                String name =
                    effect.getEffect()
                        .value()
                        .getDisplayName()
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
                    NovaStyle.feature(13, y)
                );

                y += 12;
            }
        }

        // CROSSHAIR

        if (enabled[7]) {

            int x = w / 2;
            int y = h / 2;

            int s = NovaStyle.get(7);

            int c = NovaStyle.feature(7, 0);

            g.fill(x-s, y, x-2, y+1, c);
            g.fill(x+2, y, x+s+1, y+1, c);

            g.fill(x, y-s, x+1, y-2, c);
            g.fill(x, y+2, x+1, y+s+1, c);
        }

        // TARGET HUD

        if (
            enabled[1]
            && target != null
            && !target.isRemoved()
            && target.level() == mc.level
            && System.currentTimeMillis()
                - targetTime
                < NovaStyle.get(1) * 1000L
        ) {

            int x = w / 2 + 18;
            int y = h / 2 + 24;

            float hp = target.getHealth();

            float max = Math.max(
                1f,
                target.getMaxHealth()
            );

            int bar = (int) (
                112 * Math.clamp(
                    hp / max, 0f, 1f
                )
            );

            int color =
                NovaStyle.feature(1, 0);

            g.fill(
                x, y,
                x + 124, y + 38,
                0xE0101014
            );

            g.fill(
                x, y,
                x + 124, y + 2,
                color
            );

            g.drawString(
                mc.font,
                target.getName().getString(),
                x + 6, y + 5,
                color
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
                0xFF303035
            );

            g.fill(
                x + 6, y + 29,
                x + 6 + bar, y + 33,
                NovaStyle.feature(1, 80)
            );
        }

        // SCREEN BORDER

        if (enabled[15]) {

            int t = NovaStyle.get(15);

            g.fill(
                0, 0, w, t,
                NovaStyle.feature(15, 0)
            );

            g.fill(
                0, h-t, w, h,
                NovaStyle.feature(15, 90)
            );

            g.fill(
                0, 0, t, h,
                NovaStyle.feature(15, 180)
            );

            g.fill(
                w-t, 0, w, h,
                NovaStyle.feature(15, 270)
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

        int color =
            NovaStyle.feature(11, x);

        g.fill(
            x, y,
            x + 18, y + 18,
            pressed
                ? color
                : 0xC018181C
        );

        g.drawCenteredString(
            font,
            text,
            x + 9,
            y + 5,
            pressed
                ? 0xFF101014
                : color
        );
    }
}
"""

client_file.write_text(
    client,
    encoding="utf-8"
)

# ==========================================
# NOVA NEW CLICKGUI
# ==========================================

write("src/main/java/dev/nova/NovaScreen.java", r"""
package dev.nova;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;

public class NovaScreen extends Screen {

    private static final String[] CATEGORIES = {
        "Combat",
        "Movement",
        "Player",
        "Render",
        "World",
        "HUD",
        "Cosmetics",
        "Themes",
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
        {},
        {}
    };

    private int category = 0;

    private int selected = -1;

    private int editor = -1;

    private static final int WHITE = 0xFFFFFFFF;
    private static final int MUTED = 0xFFAAAAAF;
    private static final int PANEL = 0xFF1C1C21;

    public NovaScreen() {
        super(Component.literal("NOVA Visuals"));
    }

    private int left() {
        return width / 2 - 156;
    }

    private int top() {
        return height / 2 - 112;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    private boolean inside(
        double mx,
        double my,
        int x,
        int y,
        int w,
        int h
    ) {

        return mx >= x
            && mx < x + w
            && my >= y
            && my < y + h;
    }

    private void box(
        GuiGraphics g,
        int x,
        int y,
        int w,
        int h,
        int color
    ) {

        g.fill(
            x + 2, y,
            x + w - 2, y + h,
            color
        );

        g.fill(
            x + 1, y + 1,
            x + 2, y + h - 1,
            color
        );

        g.fill(
            x + w - 2, y + 1,
            x + w - 1, y + h - 1,
            color
        );

        g.fill(
            x, y + 2,
            x + 1, y + h - 2,
            color
        );

        g.fill(
            x + w - 1, y + 2,
            x + w, y + h - 2,
            color
        );
    }

    private void text(
        GuiGraphics g,
        String value,
        int x,
        int y,
        int color
    ) {

        g.drawString(
            font,
            value,
            x, y,
            color
        );
    }

    private void toggle(
        GuiGraphics g,
        int x,
        int y,
        boolean state
    ) {

        box(
            g, x, y,
            23, 11,
            state
                ? NovaStyle.ui(0)
                : 0xFF414147
        );

        box(
            g,
            x + (state ? 13 : 2),
            y + 2,
            8, 7,
            state
                ? 0xFF141418
                : 0xFFBBBBBB
        );
    }

    @Override
    public void render(
        GuiGraphics g,
        int mx,
        int my,
        float delta
    ) {

        int x = left();
        int y = top();

        int accent = NovaStyle.ui(0);

        g.fill(
            0, 0,
            width, height,
            0x78000000
        );

        box(
            g,
            x - 3, y - 3,
            318, 230,
            0x60000000
        );

        box(
            g, x, y,
            312, 224,
            0xFA101014
        );

        box(
            g,
            x + 4, y + 30,
            88, 190,
            0xFF16161A
        );

        for (int i = 3; i < 309; i++) {

            g.fill(
                x + i, y,
                x + i + 1, y + 2,
                NovaStyle.ui(i)
            );
        }

        text(
            g, "N O V A",
            x + 13, y + 11,
            accent
        );

        text(
            g, "VISUALS",
            x + 74, y + 11,
            WHITE
        );

        text(
            g, "0.2.0",
            x + 266, y + 11,
            accent
        );

        for (
            int i = 0;
            i < CATEGORIES.length;
            i++
        ) {

            int cy = y + 34 + i * 20;

            boolean hover = inside(
                mx, my,
                x + 7, cy,
                82, 18
            );

            if (category == i || hover) {

                box(
                    g,
                    x + 7, cy,
                    82, 18,
                    category == i
                        ? 0xFF303035
                        : 0xFF232329
                );
            }

            if (category == i) {

                g.fill(
                    x + 7, cy + 3,
                    x + 9, cy + 15,
                    accent
                );
            }

            text(
                g,
                CATEGORIES[i],
                x + 14,
                cy + 5,
                category == i
                    ? accent
                    : MUTED
            );
        }

        if (editor >= 0) {

            renderEditor(g, x, y);
            return;
        }

        if (selected >= 0) {

            renderFeature(g, x, y);
            return;
        }

        text(
            g,
            CATEGORIES[category],
            x + 102,
            y + 37,
            accent
        );

        g.fill(
            x + 102, y + 49,
            x + 303, y + 50,
            0xFF323237
        );

        if (category == 7) {

            renderThemes(g, x, y);
            return;
        }

        if (category == 8) {

            renderSettings(g, x, y);
            return;
        }

        if (category == 6) {

            text(
                g,
                "Coming soon",
                x + 105, y + 70,
                MUTED
            );

            return;
        }

        int[] modules = MODULES[category];

        for (
            int row = 0;
            row < modules.length;
            row++
        ) {

            int id = modules[row];

            int ry = y + 56 + row * 23;

            boolean hover = inside(
                mx, my,
                x + 100, ry,
                203, 20
            );

            box(
                g,
                x + 100, ry,
                203, 20,
                hover
                    ? 0xFF2C2C33
                    : PANEL
            );

            text(
                g,
                NovaClient.FEATURES[id],
                x + 106,
                ry + 6,
                NovaClient.enabled[id]
                    ? WHITE
                    : MUTED
            );

            box(
                g,
                x + 261,
                ry + 6,
                8, 8,
                NovaStyle.feature(id, 0)
            );

            toggle(
                g,
                x + 275,
                ry + 5,
                NovaClient.enabled[id]
            );
        }

        text(
            g,
            "RMB: Settings",
            x + 103,
            y + 207,
            MUTED
        );
    }

    private void renderFeature(
        GuiGraphics g,
        int x,
        int y
    ) {

        int id = selected;

        text(
            g,
            "< Back",
            x + 102, y + 37,
            NovaStyle.ui(0)
        );

        text(
            g,
            NovaClient.FEATURES[id],
            x + 155, y + 37,
            WHITE
        );

        box(
            g,
            x + 101, y + 57,
            201, 20,
            PANEL
        );

        text(
            g,
            "Enabled",
            x + 107, y + 63,
            WHITE
        );

        toggle(
            g,
            x + 274, y + 62,
            NovaClient.enabled[id]
        );

        box(
            g,
            x + 101, y + 82,
            201, 20,
            PANEL
        );

        text(
            g,
            "Custom Color",
            x + 107, y + 88,
            WHITE
        );

        toggle(
            g,
            x + 274, y + 87,
            NovaStyle.custom[id]
        );

        box(
            g,
            x + 101, y + 107,
            201, 20,
            PANEL
        );

        text(
            g,
            "Choose Color",
            x + 107, y + 113,
            WHITE
        );

        box(
            g,
            x + 274, y + 111,
            23, 12,
            NovaStyle.feature(id, 0)
        );

        text(
            g,
            NovaStyle.PARAMS[id]
                + ": " + NovaStyle.values[id],
            x + 105,
            y + 139,
            WHITE
        );

        int min = NovaStyle.MIN[id];
        int max = NovaStyle.MAX[id];

        float progress = (
            NovaStyle.values[id] - min
        ) / (float) (max - min);

        box(
            g,
            x + 105, y + 155,
            190, 8,
            0xFF35353B
        );

        int amount = (int) (190 * progress);

        if (amount >= 5) {

            box(
                g,
                x + 105, y + 155,
                amount, 8,
                NovaStyle.ui(0)
            );
        }

        box(
            g,
            x + 101, y + 183,
            201, 20,
            PANEL
        );

        text(
            g,
            "Reset Feature",
            x + 107,
            y + 189,
            WHITE
        );
    }

    private void renderThemes(
        GuiGraphics g,
        int x,
        int y
    ) {

        for (int i = 0; i < 4; i++) {

            int ry = y + 57 + i * 26;

            box(
                g,
                x + 101, ry,
                201, 22,
                PANEL
            );

            text(
                g,
                NovaStyle.GROUPS[i] + " Color",
                x + 107,
                ry + 7,
                WHITE
            );

            box(
                g,
                x + 271,
                ry + 5,
                25, 12,
                NovaStyle.color(i, 0)
            );
        }

        box(
            g,
            x + 101, y + 169,
            201, 20,
            PANEL
        );

        text(
            g,
            "Reset Colors & Values",
            x + 107, y + 175,
            WHITE
        );

        text(
            g,
            "Click a row to edit",
            x + 105, y + 204,
            MUTED
        );
    }

    private void renderSettings(
        GuiGraphics g,
        int x,
        int y
    ) {

        text(
            g,
            "Rainbow Speed: "
                + NovaClient.rgbSpeed,
            x + 104, y + 65,
            WHITE
        );

        for (int i = 0; i < 10; i++) {

            box(
                g,
                x + 105 + i * 19,
                y + 83,
                16, 12,
                i < NovaClient.rgbSpeed
                    ? NovaStyle.ui(i * 30)
                    : 0xFF35353B
            );
        }

        text(
            g,
            "Auto Save: ON",
            x + 105, y + 115,
            NovaStyle.ui(0)
        );

        text(
            g,
            "Menu: Right Shift",
            x + 105, y + 136,
            WHITE
        );

        text(
            g,
            "LMB: Toggle",
            x + 105, y + 157,
            MUTED
        );

        text(
            g,
            "RMB: Configure",
            x + 105, y + 175,
            MUTED
        );

        text(
            g,
            "NOVA Visuals 0.2.0",
            x + 105, y + 204,
            NovaStyle.ui(0)
        );
    }

    private void renderEditor(
        GuiGraphics g,
        int x,
        int y
    ) {

        int id = editor;

        text(
            g,
            "< Back",
            x + 102, y + 37,
            NovaStyle.ui(0)
        );

        text(
            g,
            "Color Picker",
            x + 157, y + 37,
            WHITE
        );

        int color = NovaStyle.colors[id];

        box(
            g,
            x + 102, y + 54,
            198, 19,
            PANEL
        );

        text(
            g,
            String.format(
                "#%06X",
                color & 0xFFFFFF
            ),
            x + 108, y + 60,
            WHITE
        );

        box(
            g,
            x + 259, y + 58,
            35, 11,
            NovaStyle.color(id, 0)
        );

        for (int i = 0; i < 10; i++) {

            box(
                g,
                x + 104 + i * 19,
                y + 80,
                15, 14,
                0xFF000000
                | NovaStyle.PRESETS[i]
            );
        }

        int[] channels = {
            (color >> 16) & 255,
            (color >> 8) & 255,
            color & 255
        };

        int[] channelColors = {
            0xFFFF5555,
            0xFF55FF77,
            0xFF5588FF
        };

        String[] names = {
            "R", "G", "B"
        };

        for (int i = 0; i < 3; i++) {

            int ry = y + 104 + i * 23;

            text(
                g,
                names[i] + " " + channels[i],
                x + 105,
                ry,
                channelColors[i]
            );

            box(
                g,
                x + 149,
                ry,
                147, 8,
                0xFF35353B
            );

            int amount =
                channels[i] * 147 / 255;

            if (amount >= 5) {

                box(
                    g,
                    x + 149,
                    ry,
                    amount, 8,
                    channelColors[i]
                );
            }
        }

        box(
            g,
            x + 102, y + 172,
            198, 20,
            PANEL
        );

        text(
            g,
            "Rainbow",
            x + 108, y + 178,
            WHITE
        );

        toggle(
            g,
            x + 271, y + 177,
            NovaStyle.rainbow[id]
        );

        text(
            g,
            "Auto Save",
            x + 105, y + 204,
            MUTED
        );
    }

    @Override
    public boolean mouseClicked(
        MouseButtonEvent event,
        boolean doubleClick
    ) {

        int button = event.button();

        if (button != 0 && button != 1) {
            return false;
        }

        double mx = event.x();
        double my = event.y();

        int x = left();
        int y = top();

        if (button == 0) {

            for (
                int i = 0;
                i < CATEGORIES.length;
                i++
            ) {

                int cy = y + 34 + i * 20;

                if (inside(
                    mx, my,
                    x + 7, cy,
                    82, 18
                )) {

                    category = i;
                    selected = -1;
                    editor = -1;

                    return true;
                }
            }
        }

        if (editor >= 0) {

            if (button != 0) return false;

            return clickEditor(mx, my, x, y);
        }

        if (selected >= 0) {

            if (button != 0) return false;

            return clickFeature(mx, my, x, y);
        }

        if (category == 7) {

            if (button != 0) return false;

            for (int i = 0; i < 4; i++) {

                int ry = y + 57 + i * 26;

                if (inside(
                    mx, my,
                    x + 101, ry,
                    201, 22
                )) {

                    editor = i;
                    return true;
                }
            }

            if (inside(
                mx, my,
                x + 101, y + 169,
                201, 20
            )) {

                NovaStyle.reset();
                NovaClient.save();

                return true;
            }

            return false;
        }

        if (category == 8) {

            if (button != 0) return false;

            for (int i = 0; i < 10; i++) {

                if (inside(
                    mx, my,
                    x + 105 + i * 19,
                    y + 83,
                    16, 12
                )) {

                    NovaClient.rgbSpeed = i + 1;
                    NovaClient.save();

                    return true;
                }
            }

            return false;
        }

        int[] modules = MODULES[category];

        for (
            int row = 0;
            row < modules.length;
            row++
        ) {

            int id = modules[row];

            int ry = y + 56 + row * 23;

            if (inside(
                mx, my,
                x + 100, ry,
                203, 20
            )) {

                if (button == 1) {

                    selected = id;

                } else {

                    NovaClient.enabled[id] =
                        !NovaClient.enabled[id];

                    NovaClient.save();
                }

                return true;
            }
        }

        return false;
    }

    private boolean clickFeature(
        double mx,
        double my,
        int x,
        int y
    ) {

        int id = selected;

        if (inside(
            mx, my,
            x + 100, y + 31,
            53, 19
        )) {

            selected = -1;
            return true;
        }

        if (inside(
            mx, my,
            x + 101, y + 57,
            201, 20
        )) {

            NovaClient.enabled[id] =
                !NovaClient.enabled[id];

        } else if (inside(
            mx, my,
            x + 101, y + 82,
            201, 20
        )) {

            NovaStyle.custom[id] =
                !NovaStyle.custom[id];

        } else if (inside(
            mx, my,
            x + 101, y + 107,
            201, 20
        )) {

            NovaStyle.custom[id] = true;

            editor = id + 4;

        } else if (inside(
            mx, my,
            x + 105, y + 150,
            191, 18
        )) {

            double percent = Math.clamp(
                (mx - x - 105) / 190.0,
                0.0,
                1.0
            );

            int min = NovaStyle.MIN[id];
            int max = NovaStyle.MAX[id];

            NovaStyle.values[id] =
                min + (int) Math.round(
                    percent * (max - min)
                );

        } else if (inside(
            mx, my,
            x + 101, y + 183,
            201, 20
        )) {

            NovaStyle.values[id] =
                NovaStyle.DEFAULTS[id];

            NovaStyle.custom[id] = false;

            NovaStyle.colors[id + 4] =
                0xFFFFFF;

            NovaStyle.rainbow[id + 4] =
                false;

        } else {
            return false;
        }

        NovaClient.save();

        return true;
    }

    private boolean clickEditor(
        double mx,
        double my,
        int x,
        int y
    ) {

        int id = editor;

        if (inside(
            mx, my,
            x + 100, y + 31,
            53, 19
        )) {

            editor = -1;
            return true;
        }

        for (int i = 0; i < 10; i++) {

            if (inside(
                mx, my,
                x + 104 + i * 19,
                y + 80,
                15, 14
            )) {

                NovaStyle.colors[id] =
                    NovaStyle.PRESETS[i];

                NovaStyle.rainbow[id] = false;

                NovaClient.save();

                return true;
            }
        }

        for (int i = 0; i < 3; i++) {

            int ry = y + 104 + i * 23;

            if (inside(
                mx, my,
                x + 149, ry - 3,
                148, 14
            )) {

                int value = (int) Math.round(
                    Math.clamp(
                        (mx - x - 149)
                            / 147.0,
                        0.0,
                        1.0
                    ) * 255
                );

                int shift = (2 - i) * 8;

                int old = NovaStyle.colors[id];

                NovaStyle.colors[id] =
                    (old & ~(255 << shift))
                    | (value << shift);

                NovaStyle.rainbow[id] = false;

                NovaClient.save();

                return true;
            }
        }

        if (inside(
            mx, my,
            x + 102, y + 172,
            198, 20
        )) {

            NovaStyle.rainbow[id] =
                !NovaStyle.rainbow[id];

            NovaClient.save();

            return true;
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
# UPDATE MOD METADATA
# ==========================================

metadata_path = (
    root / "src/main/resources/fabric.mod.json"
)

metadata = json.loads(
    metadata_path.read_text(
        encoding="utf-8"
    )
)

metadata["version"] = "0.2.0"

metadata["description"] = (
    "NOVA Visuals - Customization Update"
)

metadata_path.write_text(
    json.dumps(metadata, indent=4),
    encoding="utf-8"
)

# Keep original JAR filename temporarily
# for compatibility with existing GitHub Actions.

print("")
print("======================================")
print("       NOVA VISUALS 0.2.0")
print("======================================")
print("9 categories")
print("16 configurable features")
print("Independent colors")
print("RGB color picker")
print("Right-click settings")
print("Automatic saving")
print("======================================")
print("Project generation complete!")
print("Categories: 8")
print("Features: 16")
print("Project generated successfully!")
print("===================================")


# =========================================================
# NOVA VISUALS 0.3.0 - UNIVERSE UPDATE
# MINECRAFT 1.21.11 FABRIC
# APPEND TO THE END OF create_nova.py
# =========================================================

from pathlib import Path
import json

root = Path("NOVA-Visuals")

print("[NOVA] Installing Universe Update 0.3.0")


def nova_write(path, content):
    file = root / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(
        content.strip() + "\n",
        encoding="utf-8"
    )
    print("[NOVA]", path)


# Remove obsolete generated settings class

old_style = root / "src/main/java/dev/nova/NovaStyle.java"

if old_style.exists():
    old_style.unlink()


# =========================================================
# CONFIGURATION
# =========================================================

nova_write("src/main/java/dev/nova/NovaConfig.java", r"""
package dev.nova;

import net.fabricmc.loader.api.FabricLoader;

import java.awt.Color;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Properties;

public final class NovaConfig {

    public static final String[] CATEGORIES = {
        "Combat",
        "Movement",
        "Player",
        "Render",
        "World",
        "Cosmetics",
        "HUD",
        "Themes",
        "Settings"
    };

    public static final String[] NAMES = {
        "Hit Particles",
        "Target HUD",
        "Damage Tint",
        "Hit Rings",
        "Critical Stars",

        "Jump Circles",
        "Trails",
        "Landing Effect",
        "Sprint Particles",
        "Footsteps",
        "Double Helix",

        "Death Effect",
        "Healing Effect",
        "Low HP Vignette",
        "Player Aura",

        "Custom Crosshair",
        "Screen Border",
        "Center Dot",
        "Fireflies",

        "Ambient Stars",
        "Snow Dust",
        "Magic Sparks",
        "Ground Mist",

        "Halo",
        "Wings",
        "Crown",
        "Orbit",
        "Heart",
        "Galaxy",

        "Watermark",
        "ArrayList",
        "Keystrokes",
        "Coordinates",
        "Armor HUD",
        "Potion HUD",
        "Speedometer",
        "Clock",
        "Health HUD"
    };

    public static final int[][] MODULES = {
        {0,1,2,3,4},
        {5,6,7,8,9,10},
        {11,12,13,14},
        {15,16,17,18},
        {19,20,21,22},
        {23,24,25,26,27,28},
        {29,30,31,32,33,34,35,36,37},
        {},
        {}
    };

    public static final String[] GROUP_NAMES = {
        "Client Color",
        "Visuals Color",
        "HUD Color",
        "Particles Color"
    };

    public static final int[] PRESETS = {
        0xFFFFFF,
        0xAAAAAA,
        0xFF4141,
        0xFF8A32,
        0xFFDA44,
        0x55F58A,
        0x45F4FF,
        0x4784FF,
        0xA755FF,
        0xFF62C5
    };

    public static final int COUNT = NAMES.length;

    public static final boolean[] enabled =
        new boolean[COUNT];

    public static final boolean[] custom =
        new boolean[COUNT];

    public static final int[] strength =
        new int[COUNT];

    public static final int[] colors =
        new int[COUNT + 4];

    public static final boolean[] rainbow =
        new boolean[COUNT + 4];

    public static final int[] mode =
        new int[COUNT];

    public static int rgbSpeed = 4;
    public static int opacity = 95;
    public static int particleBudget = 90;

    private static final Path FILE =
        FabricLoader.getInstance()
            .getConfigDir()
            .resolve("nova-universe.properties");

    public static void defaults() {

        for (int i = 0; i < COUNT; i++) {
            enabled[i] = false;
            custom[i] = false;
            strength[i] = 5;
            mode[i] = 0;
        }

        int[] active = {
            0,1,2,5,6,7,11,12,15,
            18,29,31,32,33,34,35
        };

        for (int id : active) {
            enabled[id] = true;
        }

        for (int i = 0; i < colors.length; i++) {
            colors[i] = 0xFFFFFF;
            rainbow[i] = false;
        }

        rgbSpeed = 4;
        opacity = 95;
        particleBudget = 90;
    }

    public static int group(int id) {

        if (
            id == 1
            || id >= 29
            || id == 15
            || id == 16
            || id == 17
        ) return 2;

        if (
            id == 0
            || id == 2
            || id == 3
            || id == 4
            || id == 11
            || id == 12
            || id == 18
            || (id >= 19 && id <= 22)
        ) return 3;

        return 1;
    }

    public static int source(int id) {
        return custom[id]
            ? id + 4
            : group(id);
    }

    public static int color(int index, int offset) {

        if (rainbow[index]) {

            float hue = (
                System.currentTimeMillis()
                % 60000L
            ) * rgbSpeed / 15000f;

            hue += offset / 360f;

            return Color.HSBtoRGB(
                hue % 1f,
                0.78f,
                1f
            );
        }

        return 0xFF000000 | colors[index];
    }

    public static int fx(int id, int offset) {
        return color(source(id), offset);
    }

    public static int ui(int offset) {
        return color(0, offset);
    }

    public static int alpha(int c, int a) {

        return (
            Math.clamp(a, 0, 255) << 24
        ) | (c & 0xFFFFFF);
    }

    public static int contrast(int c) {

        int r = (c >> 16) & 255;
        int g = (c >> 8) & 255;
        int b = c & 255;

        return r * 299 + g * 587 + b * 114
            > 140000
            ? 0xFF101014
            : 0xFFFFFFFF;
    }

    private static int read(
        Properties p,
        String key,
        int fallback
    ) {

        try {

            return Integer.parseInt(
                p.getProperty(
                    key,
                    Integer.toString(fallback)
                )
            );

        } catch (Exception e) {
            return fallback;
        }
    }

    public static void load() {

        defaults();

        if (!Files.exists(FILE)) return;

        Properties p = new Properties();

        try (var in = Files.newInputStream(FILE)) {

            p.load(in);

            for (int i = 0; i < COUNT; i++) {

                enabled[i] = Boolean.parseBoolean(
                    p.getProperty(
                        "enabled." + i,
                        Boolean.toString(enabled[i])
                    )
                );

                custom[i] = Boolean.parseBoolean(
                    p.getProperty(
                        "custom." + i,
                        "false"
                    )
                );

                strength[i] = Math.clamp(
                    read(p, "power." + i, 5),
                    1, 10
                );

                mode[i] = Math.clamp(
                    read(p, "mode." + i, 0),
                    0, 2
                );
            }

            for (int i = 0; i < colors.length; i++) {

                colors[i] =
                    read(p, "color." + i, 0xFFFFFF)
                    & 0xFFFFFF;

                rainbow[i] = Boolean.parseBoolean(
                    p.getProperty(
                        "rainbow." + i,
                        "false"
                    )
                );
            }

            rgbSpeed = Math.clamp(
                read(p, "rgbSpeed", 4), 1, 10
            );

            opacity = Math.clamp(
                read(p, "opacity", 95), 40, 100
            );

            particleBudget = Math.clamp(
                read(p, "budget", 90), 20, 200
            );

        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public static void save() {

        Properties p = new Properties();

        for (int i = 0; i < COUNT; i++) {

            p.setProperty(
                "enabled." + i,
                Boolean.toString(enabled[i])
            );

            p.setProperty(
                "custom." + i,
                Boolean.toString(custom[i])
            );

            p.setProperty(
                "power." + i,
                Integer.toString(strength[i])
            );

            p.setProperty(
                "mode." + i,
                Integer.toString(mode[i])
            );
        }

        for (int i = 0; i < colors.length; i++) {

            p.setProperty(
                "color." + i,
                Integer.toString(colors[i])
            );

            p.setProperty(
                "rainbow." + i,
                Boolean.toString(rainbow[i])
            );
        }

        p.setProperty(
            "rgbSpeed",
            Integer.toString(rgbSpeed)
        );

        p.setProperty(
            "opacity",
            Integer.toString(opacity)
        );

        p.setProperty(
            "budget",
            Integer.toString(particleBudget)
        );

        try {

            Files.createDirectories(FILE.getParent());

            try (var out = Files.newOutputStream(FILE)) {
                p.store(out, "NOVA Visuals Universe");
            }

        } catch (Exception e) {
            e.printStackTrace();
        }
    }
}
""")


# =========================================================
# MAIN CLIENT
# =========================================================

nova_write("src/main/java/dev/nova/NovaClient.java", r"""
package dev.nova;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.event.player.AttackEntityCallback;

import net.minecraft.client.Minecraft;
import net.minecraft.resources.Identifier;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;

import org.lwjgl.glfw.GLFW;

import static dev.nova.NovaConfig.*;

public class NovaClient implements ClientModInitializer {

    public static LivingEntity target;

    public static long targetTime;

    private boolean shift;

    private boolean ground;

    private boolean dead;

    private float previousHealth;

    private Object previousPlayer;

    @Override
    public void onInitializeClient() {

        NovaConfig.load();

        ClientTickEvents.END_CLIENT_TICK.register(
            this::tick
        );

        HudElementRegistry.addLast(
            Identifier.fromNamespaceAndPath(
                "novavisuals",
                "universe"
            ),
            (g, delta) -> NovaHud.render(g)
        );

        AttackEntityCallback.EVENT.register(
            (player, world, hand, entity, hit) -> {

                Minecraft mc =
                    Minecraft.getInstance();

                if (
                    player != mc.player
                    || world != mc.level
                ) return InteractionResult.PASS;

                if (entity instanceof LivingEntity living) {

                    target = living;

                    targetTime =
                        System.currentTimeMillis();

                    double x = living.getX();
                    double y = living.getY() + 1;
                    double z = living.getZ();

                    if (enabled[0]) {

                        NovaEffects.burst(
                            0, x, y, z,
                            strength[0] * 5
                        );
                    }

                    if (enabled[3]) {

                        NovaEffects.ring(
                            3, x, y, z,
                            0.25 + strength[3] * 0.1,
                            28
                        );
                    }

                    if (
                        enabled[4]
                        && !player.onGround()
                        && player.getDeltaMovement().y < 0
                    ) {

                        NovaEffects.star(
                            4, x, y, z
                        );
                    }
                }

                return InteractionResult.PASS;
            }
        );

        System.out.println(
            "[NOVA] Universe 0.3.0 loaded"
        );
    }

    private void tick(Minecraft mc) {

        if (mc.player == null || mc.level == null) {

            previousPlayer = null;
            target = null;

            NovaEffects.clear();

            return;
        }

        boolean pressed =
            GLFW.glfwGetKey(
                mc.getWindow().handle(),
                GLFW.GLFW_KEY_RIGHT_SHIFT
            ) == GLFW.GLFW_PRESS;

        if (pressed && !shift) {

            if (mc.screen == null) {

                mc.setScreen(new NovaScreen());

            } else if (mc.screen instanceof NovaScreen) {

                save();
                mc.setScreen(null);
            }
        }

        shift = pressed;

        var p = mc.player;

        if (previousPlayer != p) {

            previousPlayer = p;

            previousHealth = p.getHealth();

            ground = p.onGround();

            dead = p.isDeadOrDying();

            target = null;

            NovaEffects.clear();
        }

        if (mc.isPaused()) return;

        NovaEffects.beginTick();

        if (
            enabled[5]
            && ground
            && !p.onGround()
            && p.getDeltaMovement().y > 0.1
        ) {

            NovaEffects.wave(
                5,
                p.getX(),
                p.getY() - 0.1,
                p.getZ()
            );
        }

        if (
            enabled[7]
            && !ground
            && p.onGround()
        ) {

            NovaEffects.wave(
                7,
                p.getX(),
                p.getY() + 0.05,
                p.getZ()
            );
        }

        if (
            enabled[11]
            && !dead
            && p.isDeadOrDying()
        ) {

            NovaEffects.burst(
                11,
                p.getX(),
                p.getY() + 1,
                p.getZ(),
                strength[11] * 10
            );
        }

        if (
            enabled[12]
            && p.getHealth() > previousHealth
        ) {

            NovaEffects.burst(
                12,
                p.getX(),
                p.getY() + 1,
                p.getZ(),
                strength[12] * 3
            );
        }

        NovaEffects.tick(mc);

        previousHealth = p.getHealth();

        ground = p.onGround();

        dead = p.isDeadOrDying();
    }
}
""")


# =========================================================
# PARTICLES AND COSMETICS
# =========================================================

nova_write("src/main/java/dev/nova/NovaEffects.java", r"""
package dev.nova;

import net.minecraft.client.Minecraft;
import net.minecraft.core.particles.DustParticleOptions;

import java.util.ArrayList;
import java.util.Random;

import static dev.nova.NovaConfig.*;

public final class NovaEffects {

    private static final Random R = new Random();

    private static final double TAU =
        Math.PI * 2;

    private static int used;

    private static final ArrayList<Wave> waves =
        new ArrayList<>();

    private static class Wave {

        int id;
        int age;

        double x;
        double y;
        double z;

        Wave(int id, double x, double y, double z) {

            this.id = id;
            this.x = x;
            this.y = y;
            this.z = z;
        }
    }

    public static void clear() {
        waves.clear();
        used = 0;
    }

    public static void beginTick() {
        used = 0;
    }

    public static void wave(
        int id,
        double x,
        double y,
        double z
    ) {

        if (waves.size() >= 6) {
            waves.remove(0);
        }

        waves.add(new Wave(id, x, y, z));
    }

    private static void dust(
        int id,
        double x,
        double y,
        double z,
        int offset,
        float size
    ) {

        if (used >= particleBudget) return;

        var level = Minecraft.getInstance().level;

        if (level == null) return;

        used++;

        float scale = switch (mode[id]) {
            case 1 -> 0.6f;
            case 2 -> 1.45f;
            default -> 1f;
        };

        level.addParticle(
            new DustParticleOptions(
                fx(id, offset) & 0xFFFFFF,
                Math.clamp(
                    size * scale,
                    0.15f,
                    3f
                )
            ),
            x, y, z,
            0, 0.005, 0
        );
    }

    public static void ring(
        int id,
        double x,
        double y,
        double z,
        double radius,
        int count
    ) {

        for (int i = 0; i < count; i++) {

            double a = i * TAU / count;

            dust(
                id,
                x + Math.cos(a) * radius,
                y,
                z + Math.sin(a) * radius,
                i * 360 / count,
                0.75f
            );
        }
    }

    public static void burst(
        int id,
        double x,
        double y,
        double z,
        int count
    ) {

        for (int i = 0; i < count; i++) {

            dust(
                id,
                x + R.nextGaussian() * 0.38,
                y + R.nextGaussian() * 0.43,
                z + R.nextGaussian() * 0.38,
                R.nextInt(360),
                0.9f
            );
        }
    }

    public static void star(
        int id,
        double x,
        double y,
        double z
    ) {

        for (int i = 0; i < 40; i++) {

            double a = i * TAU / 40;

            double radius =
                (0.4 + strength[id] * 0.05)
                * (0.65 + 0.35 * Math.cos(a * 5));

            dust(
                id,
                x + Math.cos(a) * radius,
                y + Math.sin(a) * radius,
                z,
                i * 9,
                0.85f
            );
        }
    }

    public static void tick(Minecraft mc) {

        var p = mc.player;

        if (p == null) return;

        double x = p.getX();
        double y = p.getY();
        double z = p.getZ();

        int t = p.tickCount;

        double time = t * 0.12;

        boolean moving =
            p.getDeltaMovement()
                .horizontalDistanceSqr() > 0.001;

        var iterator = waves.iterator();

        while (iterator.hasNext()) {

            Wave w = iterator.next();

            if (
                !enabled[w.id]
                || w.age > 12
            ) {
                iterator.remove();
                continue;
            }

            if (w.age % 2 == 0) {

                double progress =
                    w.age / 12.0;

                double radius =
                    0.15
                    + progress
                    * (0.5 + strength[w.id] * 0.18);

                ring(
                    w.id,
                    w.x,
                    w.y,
                    w.z,
                    radius,
                    24
                );
            }

            w.age++;
        }

        // TRAILS

        if (enabled[6] && moving) {

            for (
                int i = 0;
                i < 1 + strength[6] / 2;
                i++
            ) {

                dust(
                    6,
                    x + R.nextGaussian() * 0.1,
                    y + 0.12,
                    z + R.nextGaussian() * 0.1,
                    t * 5 + i * 15,
                    0.8f
                );
            }
        }

        // SPRINT PARTICLES

        if (enabled[8] && p.isSprinting() && moving) {

            for (
                int i = 0;
                i < 1 + strength[8] / 3;
                i++
            ) {

                dust(
                    8,
                    x + R.nextGaussian() * 0.3,
                    y + R.nextDouble() * 0.35,
                    z + R.nextGaussian() * 0.3,
                    i * 50,
                    0.7f
                );
            }
        }

        // FOOTSTEPS

        if (
            enabled[9]
            && moving
            && p.onGround()
            && t % 5 == 0
        ) {

            double yaw =
                Math.toRadians(p.getYRot());

            double side =
                (t / 5) % 2 == 0 ? 0.15 : -0.15;

            ring(
                9,
                x + Math.cos(yaw) * side,
                y + 0.04,
                z + Math.sin(yaw) * side,
                0.04 + strength[9] * 0.012,
                8
            );
        }

        // DOUBLE HELIX

        if (enabled[10]) {

            for (int i = 0; i < 2; i++) {

                double a = time * 2 + i * Math.PI;

                double radius =
                    0.2 + strength[10] * 0.065;

                dust(
                    10,
                    x + Math.cos(a) * radius,
                    y + (t % 30) / 16.0,
                    z + Math.sin(a) * radius,
                    i * 180,
                    0.8f
                );
            }
        }

        // PLAYER AURA

        if (enabled[14] && t % 2 == 0) {

            for (
                int i = 0;
                i < strength[14];
                i++
            ) {

                double a = R.nextDouble() * TAU;

                dust(
                    14,
                    x + Math.cos(a) * 0.65,
                    y + R.nextDouble() * 1.9,
                    z + Math.sin(a) * 0.65,
                    i * 35,
                    0.6f
                );
            }
        }

        // AMBIENT WORLD EFFECTS

        for (int id = 18; id <= 22; id++) {

            if (!enabled[id]) continue;

            int amount = 1 + strength[id] / 4;

            for (int i = 0; i < amount; i++) {

                double a = R.nextDouble() * TAU;

                double distance =
                    1.5 + R.nextDouble() * 5;

                double height = switch (id) {
                    case 18 -> R.nextDouble() * 2.8;
                    case 19 -> 2 + R.nextDouble() * 4;
                    case 20 -> 1 + R.nextDouble() * 4;
                    case 21 -> R.nextDouble() * 1.8;
                    default -> R.nextDouble() * 0.35;
                };

                float size = switch (id) {
                    case 18 -> 0.65f;
                    case 19 -> 0.4f;
                    case 20 -> 0.8f;
                    case 21 -> 1.0f;
                    default -> 1.3f;
                };

                if (id == 20) {

                    if (used < particleBudget) {

                        used++;

                        mc.level.addParticle(
                            new DustParticleOptions(
                                fx(id, t) & 0xFFFFFF,
                                size * (
                                    mode[id] == 1
                                    ? 0.65f
                                    : mode[id] == 2
                                        ? 1.4f : 1f
                                )
                            ),
                            x + Math.cos(a) * distance,
                            y + height,
                            z + Math.sin(a) * distance,
                            0, -0.15, 0
                        );
                    }

                } else {

                    dust(
                        id,
                        x + Math.cos(a) * distance,
                        y + height,
                        z + Math.sin(a) * distance,
                        t + i * 40,
                        size
                    );
                }
            }
        }

        // COSMETICS
        // Best viewed with F5 / third-person camera.

        if (
            mc.options.getCameraType().isFirstPerson()
        ) return;

        double yaw =
            Math.toRadians(p.getYRot());

        double rightX = Math.cos(yaw);
        double rightZ = Math.sin(yaw);

        double backX = Math.sin(yaw);
        double backZ = -Math.cos(yaw);

        // HALO

        if (enabled[23] && t % 3 == 0) {

            ring(
                23, x, y + 2.15, z,
                0.2 + strength[23] * 0.035,
                18
            );
        }

        // WINGS

        if (enabled[24] && t % 2 == 0) {

            double scale =
                0.45 + strength[24] * 0.1;

            double flap =
                0.15 * Math.sin(time * 2);

            for (int side : new int[]{-1, 1}) {

                for (int i = 0; i < 12; i++) {

                    double f = i / 11.0;

                    double width =
                        side * (0.22 + f * scale);

                    double height =
                        1.3
                        + Math.sin(f * Math.PI)
                            * 0.55
                        + f * 0.4;

                    double back =
                        0.25 + f * (0.3 + flap);

                    dust(
                        24,
                        x + rightX * width
                            + backX * back,
                        y + height,
                        z + rightZ * width
                            + backZ * back,
                        i * 20,
                        0.85f
                    );

                    if (i % 2 == 0) {

                        dust(
                            24,
                            x + rightX * width
                                + backX * back,
                            y + height - f * 0.8,
                            z + rightZ * width
                                + backZ * back,
                            180 + i * 20,
                            0.7f
                        );
                    }
                }
            }
        }

        // CROWN

        if (enabled[25] && t % 3 == 0) {

            for (int i = 0; i < 20; i++) {

                double a = i * TAU / 20;

                double h =
                    i % 4 == 0
                    ? strength[25] * 0.035
                    : 0;

                dust(
                    25,
                    x + Math.cos(a) * 0.31,
                    y + 1.95 + h,
                    z + Math.sin(a) * 0.31,
                    i * 18,
                    0.85f
                );
            }
        }

        // ORBIT

        if (enabled[26]) {

            for (int i = 0; i < 3; i++) {

                double a = time + i * TAU / 3;

                double radius =
                    0.4 + strength[26] * 0.1;

                dust(
                    26,
                    x + Math.cos(a) * radius,
                    y + 1 + Math.sin(a * 2) * 0.5,
                    z + Math.sin(a) * radius,
                    i * 120,
                    1.05f
                );
            }
        }

        // HEART

        if (enabled[27] && t % 4 == 0) {

            double scale =
                0.008 + strength[27] * 0.004;

            for (int i = 0; i < 28; i++) {

                double a = i * TAU / 28;

                double hx =
                    16 * Math.pow(Math.sin(a), 3);

                double hy =
                    13 * Math.cos(a)
                    - 5 * Math.cos(2 * a)
                    - 2 * Math.cos(3 * a)
                    - Math.cos(4 * a);

                dust(
                    27,
                    x + rightX * hx * scale
                        + backX * 0.4,
                    y + 1.45 + hy * scale,
                    z + rightZ * hx * scale
                        + backZ * 0.4,
                    i * 12,
                    0.8f
                );
            }
        }

        // GALAXY

        if (enabled[28] && t % 2 == 0) {

            for (int i = 0; i < 16; i++) {

                double a = time + i * 0.55;

                double radius =
                    i * (0.018 + strength[28] * 0.008);

                dust(
                    28,
                    x + Math.cos(a) * radius,
                    y + 0.25 + i * 0.025,
                    z + Math.sin(a) * radius,
                    i * 22,
                    0.7f
                );
            }
        }
    }
}
""")


# =========================================================
# HUD
# =========================================================

nova_write("src/main/java/dev/nova/NovaHud.java", r"""
package dev.nova;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.world.entity.EquipmentSlot;

import java.time.LocalTime;
import java.time.format.DateTimeFormatter;

import static dev.nova.NovaConfig.*;

public final class NovaHud {

    private static final DateTimeFormatter TIME =
        DateTimeFormatter.ofPattern("HH:mm");

    private static int panelColor(int id) {

        return switch (mode[id]) {
            case 1 -> 0x55101014;
            case 2 -> alpha(fx(id, 0), 65);
            default -> 0xD0101014;
        };
    }

    private static void label(
        GuiGraphics g,
        int id,
        String text,
        int x,
        int y
    ) {

        var font = Minecraft.getInstance().font;

        int width = font.width(text) + 14;

        g.fill(
            x, y,
            x + width, y + 17,
            panelColor(id)
        );

        g.fill(
            x, y,
            x + 2, y + 17,
            fx(id, 0)
        );

        g.drawString(
            font, text,
            x + 7, y + 5,
            fx(id, 0)
        );
    }

    public static void render(GuiGraphics g) {

        Minecraft mc = Minecraft.getInstance();

        if (
            mc.player == null
            || mc.options.hideGui
            || mc.screen instanceof NovaScreen
        ) return;

        var p = mc.player;

        int w = mc.getWindow().getGuiScaledWidth();
        int h = mc.getWindow().getGuiScaledHeight();

        if (enabled[2] && p.hurtTime > 0) {

            int a = Math.min(
                150,
                p.hurtTime * strength[2]
            );

            int c = alpha(fx(2, 0), a);

            if (mode[2] == 0) {

                g.fill(0, 0, w, h, c);

            } else {

                int d = mode[2] == 1 ? 8 : 20;

                g.fill(0,0,w,d,c);
                g.fill(0,h-d,w,h,c);
                g.fill(0,0,d,h,c);
                g.fill(w-d,0,w,h,c);
            }
        }

        if (
            enabled[13]
            && p.getHealth()
                < p.getMaxHealth() * 0.35f
        ) {

            int thickness =
                5 + strength[13] * 2;

            for (
                int i = 0;
                i < thickness;
                i++
            ) {

                int a =
                    (thickness - i) * (
                        3 + mode[13]
                    );

                int c = alpha(fx(13, i), a);

                g.fill(i,i,w-i,i+1,c);
                g.fill(i,h-i-1,w-i,h-i,c);
                g.fill(i,i,i+1,h-i,c);
                g.fill(w-i-1,i,w-i,h-i,c);
            }
        }

        if (enabled[29]) {

            label(
                g, 29,
                "NOVA  |  " + mc.getFps()
                    + " FPS",
                2 + strength[29],
                6
            );
        }

        if (enabled[30]) {

            int y = 6;

            int spacing = 10 + strength[30];

            for (int i = 0; i < COUNT; i++) {

                if (!enabled[i]) continue;

                String s = NAMES[i];

                int x = w - mc.font.width(s) - 12;

                g.fill(
                    x - 4, y - 2,
                    w - 3, y + 10,
                    panelColor(30)
                );

                g.fill(
                    w - 3, y - 2,
                    w - 1, y + 10,
                    fx(30, i * 16)
                );

                g.drawString(
                    mc.font,
                    s, x, y,
                    fx(30, i * 16)
                );

                y += spacing;

                if (y > h - 18) break;
            }
        }

        if (enabled[31]) {

            int y = 23 + strength[31] * 3;

            key(g,"W",27,y,mc.options.keyUp.isDown());

            key(g,"A",7,y+20,mc.options.keyLeft.isDown());

            key(g,"S",27,y+20,mc.options.keyDown.isDown());

            key(g,"D",47,y+20,mc.options.keyRight.isDown());
        }

        if (enabled[32]) {

            String coords = String.format(
                "XYZ  %.1f  %.1f  %.1f",
                p.getX(), p.getY(), p.getZ()
            );

            label(
                g, 32, coords,
                6,
                h - 16 - strength[32] * 2
            );
        }

        if (enabled[33]) {

            EquipmentSlot[] slots = {
                EquipmentSlot.HEAD,
                EquipmentSlot.CHEST,
                EquipmentSlot.LEGS,
                EquipmentSlot.FEET
            };

            int x = w / 2 - 40;

            int y = h - 45 - strength[33] * 4;

            for (EquipmentSlot slot : slots) {

                var item = p.getItemBySlot(slot);

                if (!item.isEmpty()) {

                    g.fill(
                        x-1, y-1,
                        x+17, y+18,
                        panelColor(33)
                    );

                    g.fill(
                        x-1, y+17,
                        x+17, y+18,
                        fx(33, x)
                    );

                    g.renderItem(item, x, y);
                }

                x += 20;
            }
        }

        if (enabled[34]) {

            int y = 76 + strength[34] * 3;

            for (var effect : p.getActiveEffects()) {

                String name =
                    effect.getEffect()
                        .value()
                        .getDisplayName()
                        .getString();

                String duration =
                    effect.getDuration() < 0
                    ? "INF"
                    : effect.getDuration() / 20 + "s";

                label(
                    g, 34,
                    name + " " + duration,
                    6, y
                );

                y += 19;

                if (y > h - 35) break;
            }
        }

        if (enabled[35]) {

            var v = p.getDeltaMovement();

            double speed =
                Math.sqrt(
                    v.x * v.x + v.z * v.z
                ) * 20;

            label(
                g, 35,
                String.format("%.2f BPS", speed),
                6,
                h - 35 - strength[35] * 2
            );
        }

        if (enabled[36]) {

            label(
                g, 36,
                LocalTime.now().format(TIME),
                w / 2 - 22,
                3 + strength[36]
            );
        }

        if (enabled[37]) {

            label(
                g, 37,
                String.format(
                    "HP %.1f / %.1f",
                    p.getHealth(),
                    p.getMaxHealth()
                ),
                6,
                h - 55 - strength[37] * 2
            );
        }

        int cx = w / 2;
        int cy = h / 2;

        if (enabled[15]) {

            int s = 3 + strength[15];

            int c = fx(15, 0);

            int gap = 1 + mode[15] * 2;

            s = Math.max(s, gap + 2);

            g.fill(cx-s,cy,cx-gap,cy+1,c);
            g.fill(cx+gap,cy,cx+s+1,cy+1,c);

            g.fill(cx,cy-s,cx+1,cy-gap,c);
            g.fill(cx,cy+gap,cx+1,cy+s+1,c);
        }

        if (enabled[17]) {

            int r = 1 + strength[17] / 4;

            int c = fx(17, 0);

            if (mode[17] == 1) r++;

            if (mode[17] == 2) {
                c = alpha(c, 150);
            }

            g.fill(
                cx-r, cy-r,
                cx+r+1, cy+r+1,
                c
            );
        }

        if (enabled[16]) {

            int thickness =
                1 + strength[16] / 2;

            int a = switch (mode[16]) {
                case 1 -> 130;
                case 2 -> 200;
                default -> 255;
            };

            g.fill(
                0,0,w,thickness,
                alpha(fx(16,0),a)
            );

            g.fill(
                0,h-thickness,w,h,
                alpha(fx(16,90),a)
            );

            g.fill(
                0,0,thickness,h,
                alpha(fx(16,180),a)
            );

            g.fill(
                w-thickness,0,w,h,
                alpha(fx(16,270),a)
            );
        }

        var target = NovaClient.target;

        if (
            enabled[1]
            && target != null
            && target.level() == mc.level
            && !target.isRemoved()
            && System.currentTimeMillis()
                - NovaClient.targetTime
                    < strength[1] * 1000L
        ) {

            int x = Math.min(cx + 20, w - 132);
            int y = Math.min(cy + 18, h - 46);

            float hp = target.getHealth();

            float max = Math.max(
                1f,
                target.getMaxHealth()
            );

            int bar = (int) (
                Math.clamp(hp / max, 0f, 1f)
                * 114
            );

            g.fill(
                x,y,x+128,y+41,
                panelColor(1)
            );

            g.fill(
                x,y,x+128,y+2,
                fx(1,0)
            );

            String name =
                target.getName().getString();

            if (name.length() > 18) {
                name = name.substring(0, 18);
            }

            g.drawString(
                mc.font, name,
                x+7,y+6,
                fx(1,0)
            );

            g.drawString(
                mc.font,
                String.format("%.1f HP",hp),
                x+7,y+18,
                0xFFFFFFFF
            );

            g.fill(
                x+7,y+31,
                x+121,y+35,
                0xFF343438
            );

            g.fill(
                x+7,y+31,
                x+7+bar,y+35,
                fx(1,60)
            );
        }
    }

    private static void key(
        GuiGraphics g,
        String key,
        int x,
        int y,
        boolean pressed
    ) {

        int c = fx(31, x);

        g.fill(
            x,y,x+18,y+18,
            pressed ? c : panelColor(31)
        );

        g.drawCenteredString(
            Minecraft.getInstance().font,
            key,
            x+9,y+5,
            pressed ? contrast(c) : c
        );
    }
}
""")


# =========================================================
# ANIMATED CLICK GUI
# =========================================================

nova_write("src/main/java/dev/nova/NovaScreen.java", r"""
package dev.nova;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;

import static dev.nova.NovaConfig.*;

public class NovaScreen extends Screen {

    private int category;

    private int selected = -1;

    private int editor = -1;

    private int page;

    private final long opened =
        System.currentTimeMillis();

    private long lastFrame =
        System.nanoTime();

    private final float[] animations =
        new float[COUNT];

    private final float[] hover =
        new float[COUNT];

    private static final int WHITE = 0xFFF4F4F6;

    private static final int GRAY = 0xFFA0A0AC;

    private static final int CARD = 0xFF1B1B21;

    public NovaScreen() {

        super(Component.literal("NOVA Universe"));

        for (int i = 0; i < COUNT; i++) {
            animations[i] = enabled[i] ? 1 : 0;
        }
    }

    private int left() {
        return width / 2 - 157;
    }

    private int top() {

        double t = Math.min(
            1,
            (System.currentTimeMillis() - opened)
                / 230.0
        );

        return height / 2 - 113
            + (int) (15 * Math.pow(1 - t, 3));
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    private boolean hit(
        double mx,
        double my,
        int x,
        int y,
        int w,
        int h
    ) {

        return mx >= x && mx < x+w
            && my >= y && my < y+h;
    }

    private void box(
        GuiGraphics g,
        int x,
        int y,
        int w,
        int h,
        int c
    ) {

        if (w <= 0 || h <= 0) return;

        if (w < 6 || h < 6) {

            g.fill(x,y,x+w,y+h,c);
            return;
        }

        g.fill(x+3,y,x+w-3,y+h,c);

        g.fill(x+1,y+1,x+3,y+h-1,c);
        g.fill(x+w-3,y+1,x+w-1,y+h-1,c);

        g.fill(x,y+3,x+1,y+h-3,c);
        g.fill(x+w-1,y+3,x+w,y+h-3,c);
    }

    private void text(
        GuiGraphics g,
        String text,
        int x,
        int y,
        int c
    ) {
        g.drawString(font,text,x,y,c);
    }

    private void toggle(
        GuiGraphics g,
        int x,
        int y,
        float progress
    ) {

        int accent = ui(0);

        box(
            g,x,y,24,12,
            0xFF393941
        );

        box(
            g,x,y,24,12,
            alpha(accent,(int)(255*progress))
        );

        box(
            g,
            x+2+(int)(12*progress),
            y+2,
            8,8,
            progress > 0.5f
                ? contrast(accent)
                : 0xFFCCCCD0
        );
    }

    private void slider(
        GuiGraphics g,
        int x,
        int y,
        int w,
        double value,
        int color
    ) {

        double p = Math.clamp(value,0.0,1.0);

        box(g,x,y,w,6,0xFF393941);

        int filled = (int)(p*w);

        box(g,x,y,filled,6,color);

        box(
            g,
            x+Math.clamp(filled-3,0,w-6),
            y-1,
            6,8,
            0xFFFFFFFF
        );
    }

    private String parameter(int id) {

        return switch (id) {

            case 1 -> "Duration (seconds)";

            case 2,13 -> "Intensity";

            case 3,5,7,9,10,23,26,28 ->
                "Radius";

            case 4,15,17,24,25,27 ->
                "Size";

            case 16 -> "Thickness";

            case 29 -> "Position X";

            case 30 -> "Line Spacing";

            case 31,32,33,34,35,36,37 ->
                "Position Y";

            default -> "Amount";
        };
    }

    private String styleName(int id) {

        int m = mode[id];

        if (id >= 29 || id == 1) {

            return new String[]{
                "Dark", "Glass", "Tinted"
            }[m];
        }

        if (id == 2) {

            return new String[]{
                "Full", "Edges", "Wide Edges"
            }[m];
        }

        if (id == 15) {

            return new String[]{
                "Close", "Normal", "Wide"
            }[m];
        }

        if (id == 13 || id == 16 || id == 17) {

            return new String[]{
                "Classic", "Soft", "Alternative"
            }[m];
        }

        return new String[]{
            "Normal", "Fine", "Bold"
        }[m];
    }

    @Override
    public void render(
        GuiGraphics g,
        int mx,
        int my,
        float delta
    ) {

        long now = System.nanoTime();

        float dt = Math.min(
            1f,
            (now-lastFrame)/1000000000f*15f
        );

        lastFrame = now;

        int x = left();
        int y = top();

        int accent = ui(0);

        int backgroundAlpha =
            opacity * 255 / 100;

        g.fill(
            0,0,width,height,
            0x65000000
        );

        for (int i = 4; i > 0; i--) {

            box(
                g,x-i,y-i,
                314+i*2,
                226+i*2,
                0x20000000
            );
        }

        box(
            g,x,y,314,226,
            alpha(0xFF101014,backgroundAlpha)
        );

        box(
            g,x+4,y+4,
            306,25,
            0xFF17171C
        );

        box(
            g,x+4,y+33,
            88,189,
            0xFF151519
        );

        for (int i = 4; i < 310; i++) {

            g.fill(
                x+i,y,
                x+i+1,y+2,
                ui(i)
            );
        }

        box(g,x+10,y+9,14,14,accent);

        text(
            g,"N",
            x+14,y+12,
            contrast(accent)
        );

        text(
            g,"N O V A",
            x+31,y+12,
            accent
        );

        text(
            g,"UNIVERSE",
            x+91,y+12,
            GRAY
        );

        text(
            g,"v0.3.0",
            x+262,y+12,
            accent
        );

        for (
            int i=0;
            i<CATEGORIES.length;
            i++
        ) {

            int cy=y+37+i*20;

            boolean over=hit(
                mx,my,
                x+7,cy,
                82,18
            );

            if (over || category==i) {

                box(
                    g,
                    x+7,cy,
                    82,18,
                    category==i
                        ? alpha(accent,35)
                        : 0xFF25252C
                );
            }

            if (category==i) {

                box(
                    g,x+7,cy+3,
                    2,12,
                    accent
                );
            }

            text(
                g,CATEGORIES[i],
                x+15,cy+5,
                category==i
                    ? accent : GRAY
            );
        }

        if (editor >= 0) {

            drawEditor(g,x,y);
            return;
        }

        if (selected >= 0) {

            drawFeature(g,x,y);
            return;
        }

        text(
            g,CATEGORIES[category],
            x+103,y+38,
            accent
        );

        g.fill(
            x+103,y+50,
            x+304,y+51,
            0xFF303038
        );

        if (category==7) {

            drawThemes(g,x,y);
            return;
        }

        if (category==8) {

            drawSettings(g,x,y);
            return;
        }

        int[] list=MODULES[category];

        int start=page*6;

        for (
            int row=0;
            row<6 && start+row<list.length;
            row++
        ) {

            int id=list[start+row];

            int ry=y+57+row*23;

            boolean over=hit(
                mx,my,
                x+100,ry,
                205,20
            );

            float target=enabled[id]?1f:0f;

            animations[id]+=(
                target-animations[id]
            )*dt;

            hover[id]+=(
                (over?1f:0f)-hover[id]
            )*dt;

            box(
                g,x+100,ry,
                205,20,CARD
            );

            box(
                g,x+100,ry,
                205,20,
                alpha(accent,(int)(25*hover[id]))
            );

            text(
                g,NAMES[id],
                x+107+(int)(2*hover[id]),
                ry+6,
                enabled[id]?WHITE:GRAY
            );

            box(
                g,x+262,ry+6,
                8,8,
                fx(id,0)
            );

            toggle(
                g,x+276,ry+4,
                animations[id]
            );
        }

        text(
            g,"RMB: Configure",
            x+103,y+207,
            GRAY
        );

        if (list.length>6) {

            text(
                g,
                page==0?"Next >":"< Prev",
                x+261,y+207,
                accent
            );
        }
    }

    private void drawFeature(
        GuiGraphics g,
        int x,
        int y
    ) {

        int id=selected;

        text(g,"< Back",x+102,y+38,ui(0));

        text(
            g,NAMES[id],
            x+150,y+38,
            WHITE
        );

        String[] rows={
            "Enabled",
            "Custom Color",
            "Choose Color",
            "Style"
        };

        for (int i=0;i<4;i++) {

            int ry=y+56+i*24;

            box(g,x+101,ry,203,20,CARD);

            text(
                g,rows[i],
                x+107,ry+6,
                WHITE
            );
        }

        toggle(
            g,x+275,y+60,
            enabled[id]?1:0
        );

        toggle(
            g,x+275,y+84,
            custom[id]?1:0
        );

        box(
            g,x+275,y+108,
            24,12,
            fx(id,0)
        );

        String style=styleName(id);

        text(
            g,style,
            x+296-font.width(style),
            y+134,
            ui(0)
        );

        text(
            g,
            parameter(id)+": "+strength[id],
            x+105,y+157,
            WHITE
        );

        slider(
            g,x+105,y+173,
            193,
            (strength[id]-1)/9.0,
            ui(0)
        );

        box(
            g,x+101,y+192,
            203,20,CARD
        );

        text(
            g,"Reset Feature",
            x+107,y+198,
            GRAY
        );
    }

    private void drawThemes(
        GuiGraphics g,
        int x,
        int y
    ) {

        for (int i=0;i<4;i++) {

            int ry=y+57+i*27;

            box(g,x+101,ry,203,23,CARD);

            text(
                g,GROUP_NAMES[i],
                x+108,ry+7,
                WHITE
            );

            box(
                g,x+273,ry+5,
                25,13,
                color(i,0)
            );
        }

        text(
            g,"Preset Themes",
            x+105,y+170,
            GRAY
        );

        String[] names={
            "Snow","Ocean","Pink","RGB"
        };

        for (int i=0;i<4;i++) {

            box(
                g,x+102+i*51,
                y+185,
                47,21,CARD
            );

            g.drawCenteredString(
                font,
                names[i],
                x+125+i*51,
                y+191,
                WHITE
            );
        }
    }

    private void drawSettings(
        GuiGraphics g,
        int x,
        int y
    ) {

        text(
            g,"Rainbow Speed: "+rgbSpeed,
            x+105,y+62,WHITE
        );

        slider(
            g,x+105,y+77,
            192,(rgbSpeed-1)/9.0,
            ui(0)
        );

        text(
            g,"Opacity: "+opacity+"%",
            x+105,y+96,WHITE
        );

        slider(
            g,x+105,y+111,
            192,(opacity-40)/60.0,
            ui(0)
        );

        text(
            g,"Particles: "+particleBudget+" / tick",
            x+105,y+130,WHITE
        );

        slider(
            g,x+105,y+145,
            192,(particleBudget-20)/180.0,
            ui(0)
        );

        box(
            g,x+101,y+163,
            203,20,CARD
        );

        text(
            g,"Reset All Settings",
            x+107,y+169,
            WHITE
        );

        text(
            g,"Auto Save: ON",
            x+105,y+193,
            ui(0)
        );

        text(
            g,"Menu: Right Shift",
            x+105,y+207,
            GRAY
        );
    }

    private void drawEditor(
        GuiGraphics g,
        int x,
        int y
    ) {

        int id=editor;

        text(g,"< Back",x+102,y+38,ui(0));

        text(
            g,"COLOR PICKER",
            x+163,y+38,
            WHITE
        );

        int c=colors[id];

        box(g,x+101,y+55,203,20,CARD);

        text(
            g,
            String.format("#%06X",c&0xFFFFFF),
            x+108,y+61,
            WHITE
        );

        box(
            g,x+259,y+59,
            38,12,color(id,0)
        );

        for (int i=0;i<10;i++) {

            box(
                g,
                x+104+i*20,
                y+82,
                16,14,
                0xFF000000|PRESETS[i]
            );
        }

        int[] channelColors={
            0xFFFF5555,
            0xFF55FF88,
            0xFF5588FF
        };

        String[] labels={"R","G","B"};

        for (int i=0;i<3;i++) {

            int value=
                (c>>((2-i)*8))&255;

            int ry=y+106+i*23;

            text(
                g,
                labels[i]+" "+value,
                x+105,ry,
                channelColors[i]
            );

            slider(
                g,x+149,ry+1,
                147,value/255.0,
                channelColors[i]
            );
        }

        box(g,x+101,y+174,203,21,CARD);

        text(
            g,"Rainbow",
            x+108,y+180,
            WHITE
        );

        toggle(
            g,x+274,y+178,
            rainbow[id]?1:0
        );

        text(
            g,"Changes saved automatically",
            x+105,y+207,
            GRAY
        );
    }

    private double percent(
        double mx,
        int x,
        int width
    ) {

        return Math.clamp(
            (mx-x)/width,
            0.0,1.0
        );
    }

    @Override
    public boolean mouseClicked(
        MouseButtonEvent event,
        boolean doubleClick
    ) {

        int button=event.button();

        double mx=event.x();
        double my=event.y();

        int x=left();
        int y=top();

        if (button!=0 && button!=1) {
            return false;
        }

        if (button==0) {

            for (
                int i=0;
                i<CATEGORIES.length;
                i++
            ) {

                if (hit(
                    mx,my,
                    x+7,y+37+i*20,
                    82,18
                )) {

                    category=i;
                    selected=-1;
                    editor=-1;
                    page=0;

                    return true;
                }
            }
        }

        if (editor>=0) {

            if (button!=0) return false;

            clickEditor(mx,my,x,y);
            save();
            return true;
        }

        if (selected>=0) {

            if (button!=0) return false;

            clickFeature(mx,my,x,y);
            save();
            return true;
        }

        if (category==7) {

            if (button!=0) return false;

            for (int i=0;i<4;i++) {

                if (hit(
                    mx,my,
                    x+101,y+57+i*27,
                    203,23
                )) {

                    editor=i;

                    return true;
                }

                if (hit(
                    mx,my,
                    x+102+i*51,y+185,
                    47,21
                )) {

                    int[] preset={
                        0xFFFFFF,
                        0x49B9FF,
                        0xFF65C5,
                        0xFFFFFF
                    };

                    for (int j=0;j<4;j++) {

                        colors[j]=preset[i];

                        rainbow[j]=i==3;
                    }

                    save();

                    return true;
                }
            }

            return false;
        }

        if (category==8) {

            if (button!=0) return false;

            double progress=
                percent(mx,x+105,192);

            if (hit(
                mx,my,
                x+105,y+72,
                193,16
            )) {

                rgbSpeed=1+(int)Math.round(
                    progress*9
                );

            } else if (hit(
                mx,my,
                x+105,y+106,
                193,16
            )) {

                opacity=40+(int)Math.round(
                    progress*60
                );

            } else if (hit(
                mx,my,
                x+105,y+140,
                193,16
            )) {

                particleBudget=20+(int)Math.round(
                    progress*180
                );

            } else if (hit(
                mx,my,
                x+101,y+163,
                203,20
            )) {

                defaults();

            } else {
                return false;
            }

            save();

            return true;
        }

        int[] list=MODULES[category];

        if (
            list.length>6
            && hit(
                mx,my,
                x+250,y+199,
                54,22
            )
        ) {

            page=page==0?1:0;

            return true;
        }

        int start=page*6;

        for (
            int row=0;
            row<6 && start+row<list.length;
            row++
        ) {

            int id=list[start+row];

            if (hit(
                mx,my,
                x+100,y+57+row*23,
                205,20
            )) {

                if (button==1) {

                    selected=id;

                } else {

                    enabled[id]=!enabled[id];

                    save();
                }

                return true;
            }
        }

        return false;
    }

    private void clickFeature(
        double mx,
        double my,
        int x,
        int y
    ) {

        int id=selected;

        if (hit(
            mx,my,
            x+100,y+30,
            48,22
        )) {

            selected=-1;
            return;
        }

        for (int i=0;i<4;i++) {

            if (hit(
                mx,my,
                x+101,y+56+i*24,
                203,20
            )) {

                switch (i) {

                    case 0 ->
                        enabled[id]=!enabled[id];

                    case 1 ->
                        custom[id]=!custom[id];

                    case 2 -> {

                        if (!custom[id]) {

                            int parent=group(id);

                            colors[id+4]=colors[parent];

                            rainbow[id+4]=rainbow[parent];
                        }

                        custom[id]=true;
                        editor=id+4;
                    }

                    case 3 ->
                        mode[id]=(mode[id]+1)%3;
                }

                return;
            }
        }

        if (hit(
            mx,my,
            x+105,y+167,
            194,18
        )) {

            strength[id]=1+(int)Math.round(
                percent(mx,x+105,193)*9
            );

            return;
        }

        if (hit(
            mx,my,
            x+101,y+192,
            203,20
        )) {

            strength[id]=5;
            custom[id]=false;
            colors[id+4]=0xFFFFFF;
            rainbow[id+4]=false;
            mode[id]=0;
        }
    }

    private void clickEditor(
        double mx,
        double my,
        int x,
        int y
    ) {

        int id=editor;

        if (hit(
            mx,my,
            x+100,y+30,
            48,22
        )) {

            editor=-1;

            return;
        }

        for (int i=0;i<10;i++) {

            if (hit(
                mx,my,
                x+104+i*20,y+82,
                16,14
            )) {

                colors[id]=PRESETS[i];

                rainbow[id]=false;

                return;
            }
        }

        for (int i=0;i<3;i++) {

            if (hit(
                mx,my,
                x+149,y+102+i*23,
                148,17
            )) {

                int value=(int)Math.round(
                    percent(mx,x+149,147)*255
                );

                int shift=(2-i)*8;

                colors[id]=
                    (colors[id]&~(255<<shift))
                    | (value<<shift);

                rainbow[id]=false;

                return;
            }
        }

        if (hit(
            mx,my,
            x+101,y+174,
            203,21
        )) {

            rainbow[id]=!rainbow[id];
        }
    }

    @Override
    public void onClose() {

        save();

        super.onClose();
    }
}
""")


# =========================================================
# METADATA UPDATE
# =========================================================

metadata_path = root / "src/main/resources/fabric.mod.json"

metadata = json.loads(
    metadata_path.read_text(encoding="utf-8")
)

metadata["version"] = "0.3.0"
metadata["name"] = "NOVA Visuals"
metadata["description"] = (
    "NOVA Universe - customizable client visuals "
    "and particle effects for Minecraft 1.21.11"
)

metadata_path.write_text(
    json.dumps(metadata, indent=4),
    encoding="utf-8"
)


# =========================================================
# BLACK AND WHITE LOGO
# =========================================================

import struct
import zlib


def nova_chunk(name, data):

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
image = bytearray()

for y in range(size):

    image.append(0)

    for x in range(size):

        logo = (
            (25 <= x <= 39 and 26 <= y <= 102)
            or
            (88 <= x <= 102 and 26 <= y <= 102)
            or
            (
                32 <= x <= 95
                and abs(y - (1.18*x - 11)) < 9
            )
        )

        star = (
            abs(x-105)+abs(y-17) <= 6
        )

        border = (
            x < 3 or x > 124
            or y < 3 or y > 124
        )

        if logo or star:

            image.extend([248,248,255,255])

        elif border:

            image.extend([75,75,82,255])

        else:

            image.extend([13,13,17,255])


logo_png = (
    b"\x89PNG\r\n\x1a\n"
    + nova_chunk(
        b"IHDR",
        struct.pack(
            ">IIBBBBB",
            size,size,8,6,0,0,0
        )
    )
    + nova_chunk(
        b"IDAT",
        zlib.compress(bytes(image))
    )
    + nova_chunk(b"IEND",b"")
)

logo_file = (
    root
    / "src/main/resources/assets/novavisuals/icon.png"
)

logo_file.parent.mkdir(
    parents=True,
    exist_ok=True
)

logo_file.write_bytes(logo_png)


# =========================================================
# FINISHED
# =========================================================

print("")
print("========================================")
print("       NOVA VISUALS - UNIVERSE")
print("========================================")
print("Version: 0.3.0")
print("Minecraft: 1.21.11")
print("Fabric: Enabled")
print("Modules: 38")
print("Categories: 9")
print("Color Picker: Added")
print("Individual Settings: Added")
print("Cosmetics: Added")
print("Animated ClickGUI: Added")
print("Project generation completed!")
print("========================================")


# ==================================================
# NOVA VISUALS 0.4.0
# ECLIPSE UPDATE
# Requires NOVA Universe 0.3.0 generator
# ==================================================

from pathlib import Path
import json

root = Path("NOVA-Visuals")

java = root / "src/main/java/dev/nova"

print("[NOVA] Installing Eclipse Update")

if not (java / "NovaConfig.java").exists():
    raise RuntimeError(
        "NOVA Universe 0.3.0 must be installed first"
    )


def nova_patch(file, start, end, replacement):

    path = java / file

    code = path.read_text(encoding="utf-8")

    a = code.index(start)

    b = code.index(end, a + len(start))

    code = code[:a] + replacement + "\n" + code[b:]

    path.write_text(code, encoding="utf-8")


# ==================================================
# CUSTOM RENDER UTILITIES
# ==================================================

(java / "NovaRender.java").write_text(r"""
package dev.nova;

import net.minecraft.client.gui.GuiGraphics;

public final class NovaRender {

    public static void rounded(
        GuiGraphics g,
        int x,
        int y,
        int w,
        int h,
        int radius,
        int color
    ) {

        if (w <= 0 || h <= 0) return;

        int r = Math.min(
            radius,
            Math.min(w / 2, h / 2)
        );

        if (r <= 0) {

            g.fill(x, y, x+w, y+h, color);
            return;
        }

        g.fill(
            x, y+r,
            x+w, y+h-r,
            color
        );

        for (int i = 0; i < r; i++) {

            double dy = r-i-0.5;

            int inset = (int) Math.round(
                r-Math.sqrt(
                    Math.max(0,r*r-dy*dy)
                )
            );

            g.fill(
                x+inset,y+i,
                x+w-inset,y+i+1,
                color
            );

            g.fill(
                x+inset,y+h-i-1,
                x+w-inset,y+h-i,
                color
            );
        }
    }

    public static void panel(
        GuiGraphics g,
        int x,
        int y,
        int w,
        int h
    ) {

        for (int i = 3; i >= 1; i--) {

            rounded(
                g,
                x-i,y-i,
                w+i*2,h+i*2,
                7+i,
                0x18000000
            );
        }

        rounded(
            g,x,y,w,h,
            7,0xE5101017
        );

        rounded(
            g,x+1,y+1,w-2,h-2,
            6,0xA516161E
        );
    }

    public static void logo(
        GuiGraphics g,
        int x,
        int y,
        int color
    ) {

        for (int i = -5; i <= 5; i++) {

            int len = Math.max(
                1,
                (int)Math.round(
                    5*Math.pow(
                        1-Math.abs(i)/5.0,
                        2
                    )
                )
            );

            g.fill(
                x-len,y+i,
                x+len+1,y+i+1,
                color
            );
        }
    }

    public static void glow(
        GuiGraphics g,
        int x,
        int y,
        int w,
        int h,
        int color
    ) {

        for (int i = 4; i > 0; i--) {

            int alpha = 6+(4-i)*4;

            rounded(
                g,
                x-i,y-i,
                w+i*2,h+i*2,
                5+i,
                (alpha<<24)
                    | (color&0xFFFFFF)
            );
        }
    }
}
""".strip()+"\n",encoding="utf-8")


# ==================================================
# CENTER WATERMARK
# ==================================================

nova_patch(
    "NovaHud.java",
    "if (enabled[29]) {",
    "if (enabled[30]) {",
    r"""
if (enabled[29]) {

            int ping = -1;

            var connection = mc.getConnection();

            if (connection != null) {

                var info =
                    connection.getPlayerInfo(
                        p.getUUID()
                    );

                if (info != null) {
                    ping = info.getLatency();
                }
            }

            String pingText =
                ping >= 0 ? ping + " ms" : "-- ms";

            String fpsText =
                mc.getFps() + " FPS";

            int color = fx(29,0);

            int boxWidth =
                mc.font.width("NOVA")
                + mc.font.width(pingText)
                + mc.font.width(fpsText)
                + 59;

            int x = w/2-boxWidth/2;

            int y = 3+strength[29];

            NovaRender.panel(
                g,x,y,boxWidth,19
            );

            NovaRender.glow(
                g,x+6,y+5,
                9,9,color
            );

            NovaRender.logo(
                g,x+11,y+9,color
            );

            g.drawString(
                mc.font,
                "NOVA",
                x+21,y+6,
                0xFFFFFFFF
            );

            int pos =
                x+28+mc.font.width("NOVA");

            g.fill(
                pos,y+5,
                pos+1,y+14,
                0xFF393942
            );

            g.drawString(
                mc.font,
                pingText,
                pos+7,y+6,
                0xFFD8D8E0
            );

            pos+=14+mc.font.width(pingText);

            g.fill(
                pos,y+5,
                pos+1,y+14,
                0xFF393942
            );

            g.drawString(
                mc.font,
                fpsText,
                pos+7,y+6,
                color
            );
        }

        """
)


# ==================================================
# POTION HUD
# ==================================================

nova_patch(
    "NovaHud.java",
    "if (enabled[34]) {",
    "if (enabled[35]) {",
    r"""
if (
            enabled[34]
            && !p.getActiveEffects().isEmpty()
        ) {

            int panelWidth=125;

            int rows=p.getActiveEffects().size();

            int panelHeight=25+rows*14;

            int x=w-panelWidth-7;

            int y=25+strength[34]*3;

            NovaRender.panel(
                g,x,y,
                panelWidth,panelHeight
            );

            NovaRender.logo(
                g,x+10,y+10,
                fx(34,0)
            );

            g.drawString(
                mc.font,
                "Potions",
                x+20,y+6,
                0xFFFFFFFF
            );

            g.fill(
                x+7,y+19,
                x+panelWidth-7,y+20,
                0xFF30303A
            );

            int row=0;

            for (
                var effect : p.getActiveEffects()
            ) {

                String name=
                    effect.getEffect()
                        .value()
                        .getDisplayName()
                        .getString();

                int level =
                    effect.getAmplifier()+1;

                if (level>1) {

                    name+=" "+switch(level) {

                        case 2 -> "II";
                        case 3 -> "III";
                        case 4 -> "IV";
                        case 5 -> "V";
                        default ->
                            Integer.toString(level);
                    };
                }

                while (
                    mc.font.width(name)>76
                    && name.length()>1
                ) {

                    name=name.substring(
                        0,name.length()-1
                    );
                }

                int seconds=
                    effect.getDuration()/20;

                String duration=
                    effect.getDuration()<0
                    ? "INF"
                    : String.format(
                        "%d:%02d",
                        seconds/60,
                        seconds%60
                    );

                int ry=y+25+row*14;

                NovaRender.rounded(
                    g,x+7,ry+2,
                    4,4,2,
                    fx(34,row*45)
                );

                g.drawString(
                    mc.font,
                    name,
                    x+15,ry,
                    0xFFE5E5ED
                );

                g.drawString(
                    mc.font,
                    duration,
                    x+panelWidth
                        -mc.font.width(duration)-7,
                    ry,
                    seconds<10
                        && effect.getDuration()>=0
                        ? 0xFFFF7777
                        : 0xFFB9B9C8
                );

                row++;
            }
        }

        """
)


# ==================================================
# ANIMATED TARGET HUD
# ==================================================

hud_path = java / "NovaHud.java"

hud = hud_path.read_text(encoding="utf-8")

hud = hud.replace(
    "public final class NovaHud {",
    """public final class NovaHud {

    private static float animatedHealth = 0f;

    private static int lastTargetId = -1;

    private static long lastHealthFrame =
        System.nanoTime();
    """,
    1
)

hud_path.write_text(hud,encoding="utf-8")

nova_patch(
    "NovaHud.java",
    "var target = NovaClient.target;",
    "private static void key(",
    r"""
var target = NovaClient.target;

        if (
            enabled[1]
            && target != null
            && target.level()==mc.level
            && !target.isRemoved()
            && System.currentTimeMillis()
                -NovaClient.targetTime
                    < strength[1]*1000L
        ) {

            int x=Math.max(
                5,
                Math.min(w/2+25,w-144)
            );

            int y=Math.max(
                5,
                Math.min(h/2+20,h-52)
            );

            int accent=fx(1,0);

            float hp=target.getHealth();

            float maximum=Math.max(
                1f,
                target.getMaxHealth()
            );

            float progress=Math.clamp(
                hp/maximum,
                0f,1f
            );

            long now=System.nanoTime();

            float dt=Math.clamp(
                (now-lastHealthFrame)
                    /1000000000f,
                0f,0.1f
            );

            lastHealthFrame=now;

            if (lastTargetId!=target.getId()) {

                animatedHealth=progress;

                lastTargetId=target.getId();
            }

            animatedHealth+=(
                progress-animatedHealth
            )*(1f-(float)Math.exp(-12f*dt));

            NovaRender.panel(
                g,x,y,139,44
            );

            NovaRender.rounded(
                g,x+6,y+6,
                30,30,6,
                0xFF282833
            );

            NovaRender.glow(
                g,x+15,y+15,
                12,12,accent
            );

            NovaRender.logo(
                g,x+21,y+21,accent
            );

            String name=
                target.getName().getString();

            while (
                mc.font.width(name)>88
                && name.length()>1
            ) {

                name=name.substring(
                    0,name.length()-1
                );
            }

            g.drawString(
                mc.font,
                name,
                x+42,y+7,
                0xFFFFFFFF
            );

            g.drawString(
                mc.font,
                String.format(
                    "%.1f HP",hp
                ),
                x+42,y+19,
                0xFFBDBDCA
            );

            int barWidth=(int)(
                animatedHealth*91
            );

            NovaRender.rounded(
                g,x+42,y+32,
                91,5,2,
                0xFF32323D
            );

            if (barWidth>0) {

                NovaRender.rounded(
                    g,x+42,y+32,
                    barWidth,5,2,
                    accent
                );
            }
        }
    }

    """
)


# ==================================================
# UPGRADED CLICK GUI
# ==================================================

screen_path = java / "NovaScreen.java"

screen = screen_path.read_text(
    encoding="utf-8"
)

screen = screen.replace(
    '"UNIVERSE"',
    '"ECLIPSE"'
)

screen = screen.replace(
    '"v0.3.0"',
    '"v0.4.0"'
)

screen = screen.replace(
    'case 29 -> "Position X";',
    'case 29 -> "Position Y";'
)

screen_path.write_text(
    screen,
    encoding="utf-8"
)


# Rounded rendering

nova_patch(
    "NovaScreen.java",
    "private void box(",
    "private void text(",
    r"""
private void box(
        GuiGraphics g,
        int x,
        int y,
        int w,
        int h,
        int c
    ) {

        NovaRender.rounded(
            g,x,y,w,h,5,c
        );
    }

    """
)


# New toggle style

nova_patch(
    "NovaScreen.java",
    "private void toggle(",
    "private void slider(",
    r"""
private void toggle(
        GuiGraphics g,
        int x,
        int y,
        float progress
    ) {

        int accent=ui(0);

        if (progress>0.6f) {

            NovaRender.glow(
                g,x,y,24,12,
                accent
            );
        }

        NovaRender.rounded(
            g,x,y,
            24,12,6,
            0xFF363640
        );

        NovaRender.rounded(
            g,x,y,
            24,12,6,
            alpha(
                accent,
                (int)(255*progress)
            )
        );

        NovaRender.rounded(
            g,
            x+2+(int)(12*progress),
            y+2,
            8,8,4,
            progress>0.5f
                ? contrast(accent)
                : 0xFFE5E5ED
        );
    }

    """
)


# Two-column module layout

nova_patch(
    "NovaScreen.java",
    "int[] list=MODULES[category];",
    "private void drawFeature(",
    r"""
int[] list=MODULES[category];

        for (int i=0;i<list.length;i++) {

            int id=list[i];

            int col=i%2;

            int row=i/2;

            int rx=x+99+col*105;

            int ry=y+57+row*28;

            boolean over=hit(
                mx,my,
                rx,ry,
                101,24
            );

            float target=enabled[id]?1f:0f;

            animations[id]+=(
                target-animations[id]
            )*dt;

            hover[id]+=(
                (over?1f:0f)-hover[id]
            )*dt;

            box(
                g,rx,ry,
                101,24,
                0xFF1A1A21
            );

            box(
                g,rx,ry,
                101,24,
                alpha(
                    accent,
                    (int)(24*hover[id])
                )
            );

            String title=NAMES[id];

            while (
                font.width(title)>90
                && title.length()>1
            ) {

                title=title.substring(
                    0,title.length()-1
                );

                # =====================================================
# NOVA VISUALS 0.5.0 - AURORA UPDATE
# Minecraft 1.21.11 Fabric
# Russian localization + Glass UI + Particle tuning
# =====================================================

from pathlib import Path
import json

root = Path("NOVA-Visuals")
java = root / "src/main/java/dev/nova"

print("[NOVA] Installing Aurora 0.5.0")

required = [
    "NovaClient.java",
    "NovaConfig.java",
    "NovaScreen.java",
    "NovaHud.java",
    "NovaEffects.java",
    "NovaRender.java"
]

for filename in required:
    if not (java / filename).exists():
        raise RuntimeError(
            "Missing Eclipse file: " + filename
        )


def read_java(name):
    return (java / name).read_text(
        encoding="utf-8"
    )


def save_java(name, source):
    (java / name).write_text(
        source,
        encoding="utf-8"
    )
    print("[AURORA] Updated " + name)


# =====================================================
# RUSSIAN LOCALIZATION
# =====================================================

translations = {

    "Combat": "Бой",
    "Movement": "Движение",
    "Player": "Игрок",
    "Render": "Графика",
    "World": "Мир",
    "Cosmetics": "Косметика",
    "HUD": "Интерфейс",
    "Themes": "Темы",
    "Settings": "Настройки",

    "Hit Particles": "Частицы удара",
    "Target HUD": "Инфо о цели",
    "Damage Tint": "Эффект урона",
    "Hit Rings": "Кольца удара",
    "Critical Stars": "Крит. звёзды",

    "Jump Circles": "Круги прыжка",
    "Trails": "Шлейф",
    "Landing Effect": "Приземление",
    "Sprint Particles": "Частицы бега",
    "Footsteps": "Следы",
    "Double Helix": "Спираль",

    "Death Effect": "Эффект смерти",
    "Healing Effect": "Лечение",
    "Low HP Vignette": "Мало здоровья",
    "Player Aura": "Аура игрока",

    "Custom Crosshair": "Прицел",
    "Screen Border": "Рамка экрана",
    "Center Dot": "Точка прицела",
    "Fireflies": "Светлячки",

    "Ambient Stars": "Звёзды",
    "Snow Dust": "Снег",
    "Magic Sparks": "Искры",
    "Ground Mist": "Дымка",

    "Halo": "Нимб",
    "Wings": "Крылья",
    "Crown": "Корона",
    "Orbit": "Орбита",
    "Heart": "Сердце",
    "Galaxy": "Галактика",

    "Watermark": "Логотип",
    "ArrayList": "Список функций",
    "Keystrokes": "Клавиши",
    "Coordinates": "Координаты",
    "Armor HUD": "Броня",
    "Potion HUD": "Эффекты",
    "Speedometer": "Скорость",
    "Clock": "Часы",
    "Health HUD": "Здоровье",

    "Client Color": "Цвет клиента",
    "Visuals Color": "Цвет визуалов",
    "HUD Color": "Цвет интерфейса",
    "Particles Color": "Цвет частиц",

    "Enabled": "Включено",
    "Custom Color": "Свой цвет",
    "Choose Color": "Выбрать цвет",
    "Style": "Стиль",

    "Reset Feature": "Сбросить параметры",
    "Reset All Settings": "Сбросить настройки",

    "Rainbow": "Радуга",
    "Preset Themes": "Готовые темы",

    "Snow": "Снег",
    "Ocean": "Океан",
    "Pink": "Сакура",

    "Dark": "Тёмный",
    "Glass": "Стекло",
    "Tinted": "Цветной",

    "Full": "Полный",
    "Edges": "Края",
    "Wide Edges": "Широкие",

    "Close": "Близко",
    "Normal": "Обычный",
    "Wide": "Широкий",

    "Classic": "Классика",
    "Soft": "Мягкий",
    "Alternative": "Особый",

    "Fine": "Тонкий",
    "Bold": "Крупный",

    "Duration (seconds)": "Время (сек)",
    "Intensity": "Интенсивность",
    "Radius": "Радиус",
    "Size": "Размер",
    "Thickness": "Толщина",
    "Position X": "Положение X",
    "Position Y": "Положение Y",
    "Line Spacing": "Интервал",
    "Amount": "Количество",

    "RMB: Configure": "ПКМ: настройки",
    "< Back": "< Назад",

    "COLOR PICKER": "ПАЛИТРА",
    "Auto Save: ON": "Автосохранение: ВКЛ",
    "Menu: Right Shift": "Меню: правый Shift",

    "Changes saved automatically":
        "Настройки сохраняются",

    "Potions": "Эффекты"
}

for filename in [
    "NovaConfig.java",
    "NovaScreen.java",
    "NovaHud.java"
]:

    code = read_java(filename)

    for english, russian in translations.items():

        code = code.replace(
            '"' + english + '"',
            '"' + russian + '"'
        )

    save_java(filename, code)


# =====================================================
# MODERN GLASS RENDERER
# =====================================================

save_java("NovaRender.java", r"""
package dev.nova;

import net.minecraft.client.gui.GuiGraphics;

public final class NovaRender {

    public static void rounded(
        GuiGraphics g,
        int x,
        int y,
        int w,
        int h,
        int radius,
        int color
    ) {

        if (w <= 0 || h <= 0) return;

        int r = Math.min(
            radius,
            Math.min(w / 2, h / 2)
        );

        if (r <= 0) {
            g.fill(x,y,x+w,y+h,color);
            return;
        }

        if (h > r * 2) {

            g.fill(
                x,y+r,
                x+w,y+h-r,
                color
            );
        }

        for (int i = 0; i < r; i++) {

            double dy = r-i-0.5;

            int inset = (int)Math.round(
                r-Math.sqrt(
                    Math.max(0,r*r-dy*dy)
                )
            );

            g.fill(
                x+inset,y+i,
                x+w-inset,y+i+1,
                color
            );

            g.fill(
                x+inset,y+h-i-1,
                x+w-inset,y+h-i,
                color
            );
        }
    }

    public static void glow(
        GuiGraphics g,
        int x,
        int y,
        int w,
        int h,
        int color
    ) {

        for (int i = 4; i > 0; i--) {

            int a = 5+(4-i)*4;

            rounded(
                g,
                x-i,
                y-i,
                w+i*2,
                h+i*2,
                5+i,
                (a<<24)|(color&0xFFFFFF)
            );
        }
    }

    public static void panel(
        GuiGraphics g,
        int x,
        int y,
        int w,
        int h
    ) {

        rounded(
            g,x-3,y-2,
            w+6,h+6,
            9,0x23000000
        );

        rounded(
            g,x-1,y,
            w+2,h+2,
            8,0x35000000
        );

        rounded(
            g,x,y,
            w,h,
            7,0x55FFFFFF
        );

        rounded(
            g,x+1,y+1,
            w-2,h-2,
            6,0xE60C0D13
        );

        if (w > 16) {

            g.fill(
                x+8,y+1,
                x+w-8,y+2,
                0x14FFFFFF
            );
        }
    }

    public static void logo(
        GuiGraphics g,
        int x,
        int y,
        int color
    ) {

        for (int i = -5; i <= 5; i++) {

            double progress =
                1-Math.abs(i)/5.0;

            int length = Math.max(
                1,
                (int)Math.round(
                    5*progress*progress
                )
            );

            g.fill(
                x-length,y+i,
                x+length+1,y+i+1,
                color
            );
        }

        g.fill(
            x-1,y-1,
            x+2,y+2,
            0xFFFFFFFF
        );
    }
}
""".strip()+"\n")


# =====================================================
# AURORA CLICKGUI
# =====================================================

screen = read_java("NovaScreen.java")

screen = screen.replace(
    "ECLIPSE",
    "AURORA"
)

screen = screen.replace(
    "v0.4.0",
    "v0.5.0"
)

screen = screen.replace(
    "NOVA Universe",
    "NOVA Aurora"
)

screen = screen.replace(
    '"Rainbow Speed: "',
    '"Скорость RGB: "'
)

screen = screen.replace(
    '"Opacity: "',
    '"Прозрачность: "'
)

screen = screen.replace(
    '"Particles: "',
    '"Лимит частиц: "'
)

screen = screen.replace(
    '" / tick"',
    '" / тик"'
)

screen = screen.replace(
    "0xFF1B1B21",
    "0xB91B1C24"
)

screen = screen.replace(
    "0xFF1A1A21",
    "0xB91C1D25"
)

screen = screen.replace(
    "0xFF17171C",
    "0xA81A1B23"
)

screen = screen.replace(
    "0xFF151519",
    "0xA614151C"
)

screen = screen.replace(
    "0xFF25252C",
    "0xC22B2C38"
)

screen = screen.replace(
    "0xFF101014",
    "0xFF0B0C12"
)

screen = screen.replace(
    "0x65000000",
    "0x45000000"
)

screen = screen.replace(
    "0xFFA0A0AC",
    "0xFFB7B8C5"
)

screen = screen.replace(
    "/ 230.0",
    "/ 280.0"
)

screen = screen.replace(
    "1000000000f*15f",
    "1000000000f*11f"
)

screen = screen.replace(
    "25*hover[id]",
    "42*hover[id]"
)

screen = screen.replace(
    "24*hover[id]",
    "40*hover[id]"
)

screen = screen.replace(
    "alpha(accent,35)",
    "alpha(accent,44)"
)

# Improve panel border and glow

marker = """int backgroundAlpha =
            opacity * 255 / 100;"""

if marker in screen:

    screen = screen.replace(
        marker,
        marker + r"""

        NovaRender.glow(
            g,
            x-1,y-1,
            316,228,
            accent
        );
""",
        1
    )

# Improve selected category indicator

screen = screen.replace(
    """box(
                    g,x+7,cy+3,
                    2,12,
                    accent
                );""",
    """NovaRender.glow(
                    g,x+7,cy+4,
                    2,10,accent
                );

                box(
                    g,x+7,cy+3,
                    2,12,
                    accent
                );"""
)

# Update color themes

screen = screen.replace(
    "0x49B9FF",
    "0x63CCFF"
)

screen = screen.replace(
    "0xFF65C5",
    "0xFF89BF"
)

save_java("NovaScreen.java", screen)


# =====================================================
# HUD IMPROVEMENTS
# =====================================================

hud = read_java("NovaHud.java")

hud = hud.replace(
    '" ms"',
    '" мс"'
)

hud = hud.replace(
    '"-- ms"',
    '"-- мс"'
)

hud = hud.replace(
    '"%.2f BPS"',
    '"%.2f б/с"'
)

hud = hud.replace(
    '"%.1f HP"',
    '"%.1f HP"'
)

hud = hud.replace(
    "0xD0101014",
    "0xB80C0D14"
)

hud = hud.replace(
    "0x55101014",
    "0x750C0D14"
)

# Replace simple rectangular HUD panels

old_label = """g.fill(
            x, y,
            x + width, y + 17,
            panelColor(id)
        );

        g.fill(
            x, y,
            x + 2, y + 17,
            fx(id, 0)
        );"""

new_label = """NovaRender.rounded(
            g,
            x,y,
            width,17,
            5,panelColor(id)
        );

        NovaRender.rounded(
            g,
            x+2,y+4,
            2,9,
            1,fx(id,0)
        );"""

hud = hud.replace(
    old_label,
    new_label
)

# Rounded keystrokes

old_keys = """g.fill(
            x,y,x+18,y+18,
            pressed ? c : panelColor(31)
        );"""

new_keys = """if (pressed) {

            NovaRender.glow(
                g,x,y,
                18,18,c
            );
        }

        NovaRender.rounded(
            g,x,y,
            18,18,5,
            pressed ? c : panelColor(31)
        );"""

hud = hud.replace(
    old_keys,
    new_keys
)

# Smoother target health transition

hud = hud.replace(
    "Math.exp(-12f*dt)",
    "Math.exp(-8f*dt)"
)

# Avoid overlap between clock and watermark

hud = hud.replace(
    """w / 2 - 22,
                3 + strength[36]""",
    """w / 2 - 22,
                (enabled[29] ? 29 : 3)
                    + strength[36]"""
)

# Avoid overlap between potion HUD and ArrayList

hud = hud.replace(
    "int x=w-panelWidth-7;",
    """int x=enabled[30]
                ? 7
                : w-panelWidth-7;"""
)

hud = hud.replace(
    "int y=25+strength[34]*3;",
    """int y=enabled[30]
                ? 90+strength[34]*3
                : 25+strength[34]*3;"""
)

save_java("NovaHud.java", hud)


# =====================================================
# CLEANER PARTICLE EFFECTS
# =====================================================

effects = read_java("NovaEffects.java")

# Reduce oversized default dust particles

effects = effects.replace(
    "case 1 -> 0.6f;",
    "case 1 -> 0.48f;"
)

effects = effects.replace(
    "case 2 -> 1.45f;",
    "case 2 -> 1.2f;"
)

effects = effects.replace(
    "default -> 1f;",
    "default -> 0.82f;"
)

effects = effects.replace(
    "0, 0.005, 0",
    "0, 0.001, 0"
)

# Smoother trail

effects = effects.replace(
    "1 + strength[6] / 2",
    "1 + strength[6] / 4"
)

effects = effects.replace(
    "R.nextGaussian() * 0.1,",
    "R.nextGaussian() * 0.045,"
)

effects = effects.replace(
    "y + 0.12,",
    "y + 0.07,"
)

# Adjust jump and landing waves

wave_start = effects.index(
    "if (w.age % 2 == 0)"
)

wave_end = effects.index(
    "w.age++;",
    wave_start
)

effects = (
    effects[:wave_start]
    + r"""
if (
                w.age == 0
                || w.age == 5
                || w.age == 10
            ) {

                double progress =
                    w.age / 10.0;

                double eased =
                    1-Math.pow(
                        1-progress,2
                    );

                double radius =
                    0.25
                    + eased
                    * (
                        0.35
                        + strength[w.id]
                        * 0.17
                    );

                int count =
                    28+strength[w.id]*2;

                for (
                    int i=0;
                    i<count;
                    i++
                ) {

                    double a =
                        i*TAU/count
                        + w.age*0.04;

                    dust(
                        w.id,
                        w.x+Math.cos(a)*radius,
                        w.y+0.025,
                        w.z+Math.sin(a)*radius,
                        i*360/count,
                        0.55f
                    );
                }
            }

            """
    + effects[wave_end:]
)

# New particle burst shape

burst_start = effects.index(
    "public static void burst("
)

burst_end = effects.index(
    "public static void star(",
    burst_start
)

effects = (
    effects[:burst_start]
    + r"""
public static void burst(
        int id,
        double x,
        double y,
        double z,
        int count
    ) {

        for (int i=0;i<count;i++) {

            double angle =
                R.nextDouble()*TAU;

            double vertical =
                R.nextDouble()*2-1;

            double radius =
                0.18+R.nextDouble()*0.48;

            double horizontal =
                Math.sqrt(
                    1-vertical*vertical
                );

            double dx =
                Math.cos(angle)*horizontal;

            double dz =
                Math.sin(angle)*horizontal;

            float size =
                0.45f+R.nextFloat()*0.5f;

            dust(
                id,
                x+dx*radius,
                y+vertical*radius,
                z+dz*radius,
                R.nextInt(360),
                size
            );
        }
    }

    """
    + effects[burst_end:]
)

# Reduce ambient clutter

effects = effects.replace(
    "int amount = 1 + strength[id] / 4;",
    """if (
                t % 2 != 0
                && strength[id] < 7
            ) continue;

            int amount =
                1 + strength[id] / 5;"""
)

save_java("NovaEffects.java", effects)


# =====================================================
# NEW DEFAULT COLOR PRESETS
# =====================================================

config = read_java("NovaConfig.java")

config = config.replace(
    "0xFF4141",
    "0xFF5266"
)

config = config.replace(
    "0xFF8A32",
    "0xFF9955"
)

config = config.replace(
    "0xFFDA44",
    "0xFFE483"
)

config = config.replace(
    "0x55F58A",
    "0x65F7B3"
)

config = config.replace(
    "0x45F4FF",
    "0x68E9FF"
)

config = config.replace(
    "0x4784FF",
    "0x719CFF"
)

config = config.replace(
    "0xA755FF",
    "0xAF87FF"
)

config = config.replace(
    "0xFF62C5",
    "0xFF8BCB"
)

save_java("NovaConfig.java", config)


# =====================================================
# VERSION UPDATE
# =====================================================

metadata_file = (
    root
    / "src/main/resources/fabric.mod.json"
)

metadata = json.loads(
    metadata_file.read_text(
        encoding="utf-8"
    )
)

metadata["version"] = "0.5.0"

metadata["name"] = "NOVA Visuals"

metadata["description"] = (
    "NOVA Aurora - Russian GUI, glass style, "
    "custom HUD and visual effects."
)

metadata_file.write_text(
    json.dumps(
        metadata,
        indent=4,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

client = read_java("NovaClient.java")

client = client.replace(
    "Universe 0.3.0 loaded",
    "AURORA 0.5.0 loaded"
)

save_java("NovaClient.java", client)

print("")
print("======================================")
print("         NOVA AURORA 0.5.0")
print("======================================")
print("Russian localization: generated")
print("Glass panels: generated")
print("Rounded HUD: generated")
print("Neon accents: generated")
print("Particle tuning: generated")
print("Color presets: generated")
print("======================================")
print("Ready for compilation")
            }

            text(
                g,
                title,
                rx+5,ry+3,
                enabled[id]
                    ? WHITE
                    : GRAY
            );

            int c=fx(id,0);

            NovaRender.rounded(
                g,rx+6,ry+15,
                5,5,2,c
            );

            int toggleX=rx+78;

            int toggleY=ry+13;

            NovaRender.rounded(
                g,toggleX,toggleY,
                18,8,4,
                0xFF383840
            );

            NovaRender.rounded(
                g,toggleX,toggleY,
                18,8,4,
                alpha(
                    accent,
                    (int)(255*animations[id])
                )
            );

            NovaRender.rounded(
                g,
                toggleX+1
                    +(int)(10*animations[id]),
                toggleY+1,
                6,6,3,
                animations[id]>0.5f
                    ? contrast(accent)
                    : 0xFFFFFFFF
            );
        }

        text(
            g,"RMB: Configure",
            x+103,y+207,
            GRAY
        );

        text(
            g,"ECLIPSE",
            x+258,y+207,
            accent
        );
    }

    """
)


# Update mouse interaction for new layout

screen = screen_path.read_text(
    encoding="utf-8"
)

mouse_start = screen.index(
    "public boolean mouseClicked("
)

list_start = screen.index(
    "int[] list=MODULES[category];",
    mouse_start
)

list_end = screen.index(
    "private void clickFeature(",
    list_start
)

screen = screen[:list_start] + r"""
int[] list=MODULES[category];

        for (int i=0;i<list.length;i++) {

            int id=list[i];

            int col=i%2;

            int row=i/2;

            int rx=x+99+col*105;

            int ry=y+57+row*28;

            if (
                hit(
                    mx,my,
                    rx,ry,
                    101,24
                )
            ) {

                if (button==1) {

                    selected=id;

                } else {

                    enabled[id]=!enabled[id];

                    save();
                }

                return true;
            }
        }

        return false;
    }

    """ + screen[list_end:]

screen_path.write_text(
    screen,
    encoding="utf-8"
)


# ==================================================
# DEFAULT THEME
# ==================================================

config_path = java / "NovaConfig.java"

config = config_path.read_text(
    encoding="utf-8"
)

config = config.replace(
    """rgbSpeed = 4;
        opacity = 95;
        particleBudget = 90;""",
    """colors[0] = 0xFFFFFF;
        colors[1] = 0xBB99FF;
        colors[2] = 0xA287FF;
        colors[3] = 0xFFFFFF;

        rgbSpeed = 4;
        opacity = 95;
        particleBudget = 90;"""
)

config_path.write_text(
    config,
    encoding="utf-8"
)


# ==================================================
# VERSION
# ==================================================

metadata_file = (
    root
    / "src/main/resources/fabric.mod.json"
)

metadata = json.loads(
    metadata_file.read_text(encoding="utf-8")
)

metadata["version"] = "0.4.0"

metadata["description"] = (
    "NOVA Eclipse - Custom Visuals and HUD"
)

metadata_file.write_text(
    json.dumps(metadata, indent=4),
    encoding="utf-8"
)

print("===================================")
print("NOVA VISUALS 0.4.0 ECLIPSE")
print("Two-column GUI generated")
print("Animated Target HUD generated")
print("New Potion HUD generated")
print("Centered Watermark generated")
print("Rounded renderer generated")
print("===================================")
