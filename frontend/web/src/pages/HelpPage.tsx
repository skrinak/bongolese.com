import { Accordion, AccordionDetails, AccordionSummary, Box, Chip, Link, List, ListItem, ListItemText, Paper, Stack, Typography } from "@mui/material";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";
import type { ReactNode } from "react";
import { Link as RouterLink } from "react-router";
import { timelines } from "../codec/timeline";
import { ContributeForm } from "../components/ContributeForm";
import { ContributorAgreement } from "../components/ContributorAgreement";
import { AGREEMENT_VERSION } from "../legal/agreement";
import { TimelinePattern } from "../components/TimelinePattern";

function Section({ id, title, children, defaultExpanded = false }: { id: string; title: string; children: ReactNode; defaultExpanded?: boolean }) {
  return (
    <Accordion id={id} defaultExpanded={defaultExpanded} disableGutters elevation={0} sx={{ border: 1, borderColor: "divider", "&:before": { display: "none" } }}>
      <AccordionSummary expandIcon={<ExpandMoreIcon />}>
        <Typography variant="h2" component="h2">
          {title}
        </Typography>
      </AccordionSummary>
      <AccordionDetails>
        <Stack spacing={1.5}>{children}</Stack>
      </AccordionDetails>
    </Accordion>
  );
}

function Bullets({ items }: { items: ReactNode[] }) {
  return (
    <List dense disablePadding sx={{ listStyleType: "disc", pl: 3 }}>
      {items.map((item, i) => (
        <ListItem key={i} sx={{ display: "list-item", py: 0.25 }}>
          <ListItemText primary={item} />
        </ListItem>
      ))}
    </List>
  );
}

function Steps({ items }: { items: ReactNode[] }) {
  return (
    <List dense disablePadding sx={{ listStyleType: "decimal", pl: 3 }}>
      {items.map((item, i) => (
        <ListItem key={i} sx={{ display: "list-item", py: 0.25 }}>
          <ListItemText primary={item} />
        </ListItem>
      ))}
    </List>
  );
}

const TEXT_LANGUAGES = new Set(["eng", "fra", "por", "arb", "hin", "rus", "cmn", "spa", "tur", "yor", "swh", "zul", "amh", "hau", "jpn"]);

const SECTIONS = [
  ["what", "What Bongolese is"],
  ["start", "Quick start"],
  ["compose", "Composing a phrase"],
  ["listen", "Listening and decoding"],
  ["how", "How it works"],
  ["languages", "Languages and rhythms"],
  ["contribute", "Contribute samples"],
  ["agreement", "Contributor agreement"],
  ["trouble", "Troubleshooting"],
  ["privacy", "Privacy"],
  ["credits", "Credits and acknowledgements"],
] as const;

export function HelpPage() {
  return (
    <Stack spacing={3} sx={{ maxWidth: 900, mx: "auto" }}>
      <Box>
        <Typography variant="h1" gutterBottom>
          Help
        </Typography>
        <Typography color="text.secondary">Everything about using Bongolese, how it works, and how to add your own drum sounds.</Typography>
      </Box>
      <Paper sx={{ p: 2 }}>
        <Typography variant="body2" sx={{ fontWeight: 600, mb: 1 }}>
          On this page
        </Typography>
        <Stack direction="row" spacing={1} useFlexGap sx={{ flexWrap: "wrap" }}>
          {SECTIONS.map(([id, title]) => (
            <Chip
              key={id}
              label={title}
              size="small"
              variant="outlined"
              clickable
              onClick={() => {
                document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
              }}
            />
          ))}
        </Stack>
      </Paper>

      <Stack spacing={1.5}>
        <Section id="what" title="What Bongolese is" defaultExpanded>
          <Typography>
            Bongolese turns anything you type into a groove played on drums and percussion, and turns a recording of that groove back into exactly what you typed. It
            works through the International Phonetic Alphabet (IPA), the standard way to write down the sounds of any language, so it can carry words in any language
            whose sounds IPA can write.
          </Typography>
          <Typography>
            Every phrase is real music: each language plays over its own rhythm, and the drum strokes follow the sounds of the words. It is also a reliable code: error
            correction and a checksum mean the app shows you the exact text or tells you it could not, never a confident wrong answer.
          </Typography>
        </Section>

        <Section id="start" title="Quick start">
          <Steps
            items={[
              <>
                On <Link component={RouterLink} to="/">Compose</Link>, choose a language.
              </>,
              "Type a phrase and press Convert to IPA. You can correct the IPA before playing.",
              "Press Play to hear it, or WAV to download it.",
              <>
                On a second device, open <Link component={RouterLink} to="/listen">Listen</Link>, press Record, then play the phrase from the first device. Stop
                recording after the last clave; the phrase is decoded and shown.
              </>,
              "No second device? Press Decode it on Compose to decode the phrase directly, or open a downloaded WAV on Listen.",
            ]}
          />
        </Section>

        <Section id="compose" title="Composing a phrase">
          <Bullets
            items={[
              <><strong>Language.</strong> Sets the rhythm the phrase plays over, and the engine that converts text to IPA. Languages marked “IPA only” have no converter yet.</>,
              <><strong>Type text or Type IPA.</strong> Text is converted for you. IPA mode accepts any IPA, with an on-screen keyboard grouped by kind of sound; characters outside the table still work and are marked in orange.</>,
              <><strong>Send exact text.</strong> Adds your original spelling, capitals, punctuation and digits to the phrase, so the listener gets your exact words rather than just their sounds. It makes the phrase longer.</>,
              <><strong>The symbol strip.</strong> Each IPA symbol is played as two strokes, shown as two coloured dots. The first follows how the sound is made (for example, all plosives start on the rimshot); the second follows where in the mouth.</>,
              <><strong>Tempo and swing.</strong> Change the feel freely; the phrase decodes the same way at any setting.</>,
              <><strong>Notation.</strong> One row per rhythm cycle. Circles are claves (the language's rhythm); coloured squares are data strokes; the underline shows which part of the phrase each stroke carries. The current stroke is outlined while it plays.</>,
            ]}
          />
        </Section>

        <Section id="listen" title="Listening and decoding">
          <Bullets
            items={[
              <><strong>Start before the first clave</strong> and stop after the last one. Each phrase opens with one cycle of the rhythm alone, then a call that plays every stroke once; the decoder uses both to find the start and to tune itself to the speaker and room.</>,
              <><strong>Play it loud and close.</strong> Half a metre to a metre between devices, in a quiet room, works best. Phone speakers lose deep bass, so the kit is built from sounds that survive them.</>,
              <><strong>Audio files</strong> (WAV, MP3, M4A and others) decode exactly when they are a direct copy of a Bongolese phrase. A player above the result lets you listen to the file, or to your recording, while you read the decoded text.</>,
              <><strong>Over the air</strong> decoding is still being tuned. A dedicated classifier trained on real recordings is coming; until then, results through a speaker vary.</>,
              <><strong>Reading the result.</strong> “Decoded and verified” means the checksum matched. Otherwise you get the reason: the rhythm wasn't recognised, the start couldn't be confirmed, or too many strokes were misheard to repair.</>,
            ]}
          />
        </Section>

        <Section id="how" title="How it works">
          <Bullets
            items={[
              <><strong>Text to sounds.</strong> Your text is converted to IPA by eSpeak NG or Epitran, whichever measured best for that language.</>,
              <><strong>Sounds to strokes.</strong> The kit has 16 data strokes, so one stroke carries 4 bits and two strokes carry one IPA symbol. Similar sounds get similar strokes, so mistakes tend to land on near neighbours.</>,
              <><strong>Rhythm carries the language.</strong> Each language has its own clave pattern and meter, inspired by the bell and clave timelines of West African and Afro-Cuban music. You can hear which language is playing before a single word is decoded.</>,
              <><strong>The frame.</strong> Count-in, call, header (version, lengths, a language check), the phonemes, the exact text if sent, then error-correction strokes.</>,
              <><strong>Error correction.</strong> Reed–Solomon codes repair misheard or missing strokes, and a checksum guards the result.</>,
            ]}
          />
        </Section>

        <Section id="languages" title="Languages and rhythms">
          <Typography variant="body2" color="text.secondary">
            Every language can be played from IPA. “Text” means typed text is converted for you. Traditional patterns are used only where a language's own tradition
            documents one and it is not sacred; the rest are generated to be distinct.
          </Typography>
          <Stack spacing={0.75}>
            {timelines().map((t) => (
              <Stack key={t.language} direction="row" spacing={1.5} sx={{ alignItems: "center", flexWrap: "wrap" }} useFlexGap>
                <Typography sx={{ minWidth: 170 }}>{t.language === "und" ? "Direct IPA (no language)" : t.name}</Typography>
                <TimelinePattern entry={t} size={8} />
                <Chip size="small" variant="outlined" label={TEXT_LANGUAGES.has(t.language) ? "Text" : "IPA only"} />
              </Stack>
            ))}
          </Stack>
        </Section>

        <Section id="contribute" title="Contribute samples" defaultExpanded>
          <Typography>
            Bongolese is growing its vocabulary. The next kit is Indian percussion, and we are collecting recordings of single strokes so the best-sounding,
            most distinct ones can be chosen. Every sample is listened to before it joins a kit.
          </Typography>
          <Typography variant="h3">What we're looking for now</Typography>
          <Typography variant="body2" color="text.secondary">
            Phone speakers barely play deep bass, so Bongolese needs strokes whose character is in the attack: sharp, bright and short. Our tests on mridangam
            recordings found that treble strokes such as ta, tha and num came through clearly, while deep strokes such as thom, tham and dheem blurred together.
          </Typography>
          <Typography variant="body2" sx={{ fontWeight: 600 }}>
            Most wanted
          </Typography>
          <Bullets
            items={[
              "Tabla, on the dayan (the smaller, right-hand drum): na/ta, tin, te, tit, and other sharp bols.",
              "Mridangam: ta, tha, num and chapu (cha).",
              "Pakhawaj, dholak and khol: their sharp, high strokes.",
              "Ghatam: the sharp strokes made with fingers, nails and rings.",
              "Kanjira: slaps and finger strokes.",
              "Thavil and chenda: stick strokes.",
              "Manjira, jhanj and other small cymbals, played damped or short.",
            ]}
          />
          <Typography variant="body2" sx={{ fontWeight: 600 }}>
            Also welcome, lower priority
          </Typography>
          <Bullets
            items={[
              "Deep strokes: tabla bayan (ge/ghe), the mridangam and pakhawaj bass heads (thom, dheem), gumki slides, dhol bass and morsing. Today they blur on phone speakers, but we are keeping them for headphones and future devices.",
              "Any other percussion: choose Other and describe it.",
            ]}
          />
          <Typography variant="h3">How to record</Typography>
          <Bullets
            items={[
              "One stroke per file, with a little silence before and after it. Five or more takes of each stroke, at soft, medium and loud dynamics, helps a lot.",
              "A quiet room with little echo. Hold the microphone or phone 30–50 cm from the instrument and keep it in the same place for every take.",
              "Let each stroke ring out naturally; we trim it. Avoid effects, reverb, compression and noise reduction.",
              "WAV or FLAC at 44.1 or 48 kHz is ideal. Phone voice-memo files (M4A) are fine if that is what you have.",
              "Name the stroke the way you would teach it, and add the instrument's tuning in the notes if you know it.",
            ]}
          />
          <Typography variant="h3">Licence and credit</Typography>
          <Typography>
            Bongolese grows from volunteer recordings: contributions are unpaid, and every one becomes open. Uploading means accepting the Bongolese Contributor
            Agreement, which dedicates your recordings to the public domain under CC0 1.0, so they can ship in the apps and anyone may use them for any purpose. CC0
            is the standard licence for open sample libraries; software licences such as MIT are not designed for audio. Add your name if you would like to be
            credited.{" "}
            <Link
              component="button"
              type="button"
              onClick={() => {
                document.getElementById("agreement")?.scrollIntoView({ behavior: "smooth", block: "start" });
              }}
            >
              Read the agreement
            </Link>
            .
          </Typography>
          <Paper sx={{ p: { xs: 2, sm: 3 }, mt: 1 }}>
            <ContributeForm />
          </Paper>
        </Section>

        <Section id="agreement" title={`Contributor agreement (version ${AGREEMENT_VERSION})`}>
          <ContributorAgreement />
        </Section>

        <Section id="trouble" title="Troubleshooting">
          <Bullets
            items={[
              <><strong>No sound on a phone.</strong> Turn the volume up. On iPhone, turn off silent mode, or the browser stays quiet. Press Play again after the page has finished loading the kit.</>,
              <><strong>“Type text” is greyed out.</strong> That language has no text converter yet, or the converter can't be reached; type IPA instead.</>,
              <><strong>The first conversion is slow.</strong> The converter wakes up on the first request after a quiet spell; it takes a few seconds, then responds quickly.</>,
              <><strong>Decoding failed.</strong> Record from the very first clave, move the devices closer, play louder, or choose a slower tempo. Some browsers keep voice processing on the microphone; the Listen page warns you if so.</>,
              <><strong>Phrases are long.</strong> Turn off Send exact text for shorter phrases, or use fewer words. Shorter phrases are coming.</>,
            ]}
          />
        </Section>

        <Section id="privacy" title="Privacy">
          <Bullets
            items={[
              "Text you convert is sent to the Bongolese text-to-IPA service and is not stored.",
              "Recordings you decode never leave your device.",
              "Contributed samples, and the name, email and notes you add, are stored privately and used only to build the kits and contact you about your recording. Name and email are optional, and you can ask for them to be deleted. The contributor agreement explains this in full.",
            ]}
          />
        </Section>

        <Section id="credits" title="Credits and acknowledgements">
          <Bullets
            items={[
              <>The current kit uses the <Link href="https://github.com/sgossner/VCSL" target="_blank" rel="noreferrer">Versilian Community Sample Library</Link> (CC0).</>,
              <>Text is converted by <Link href="https://github.com/espeak-ng/espeak-ng" target="_blank" rel="noreferrer">eSpeak NG</Link> and <Link href="https://github.com/dmort27/epitran" target="_blank" rel="noreferrer">Epitran</Link>.</>,
              "Drum speech is not new. The Yorùbá dùndún carries the tones of speech, the bàtá drums use strokes as a code, and tabla bols are a spoken language of drum strokes in their own right. Bongolese borrows from these traditions and claims none of them.",
              "The language rhythms draw on published research into timelines, including work by Godfried Toussaint and Kofi Agawu.",
            ]}
          />
        </Section>
      </Stack>
    </Stack>
  );
}
