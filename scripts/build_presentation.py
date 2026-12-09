from pptx import Presentation
from pptx.util import Inches, Pt, Cm
from pptx.enum.text import PP_ALIGN, MSO_AUTO_SIZE
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pathlib import Path

prs = Presentation()
prs.slide_width = Inches(13.333)  # widescreen
prs.slide_height = Inches(7.5)

BRAND = RGBColor(0x1F, 0x4E, 0x79)
ACCENT = RGBColor(0x2E, 0x75, 0xB6)
GREEN = RGBColor(0x2E, 0x7D, 0x32)
RED = RGBColor(0xC6, 0x28, 0x28)
MUTED = RGBColor(0x44, 0x44, 0x44)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

def add_bg(slide, color=RGBColor(0xFB, 0xFC, 0xFE)):
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = color

def add_title_bar(slide, title, subtitle=None):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(1.0))
    bar.fill.solid(); bar.fill.fore_color.rgb = BRAND; bar.line.fill.background()
    tx = slide.shapes.add_textbox(Inches(0.5), Inches(0.18), Inches(12), Inches(0.5))
    p = tx.text_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(28); p.font.bold = True; p.font.color.rgb = WHITE
    if subtitle:
        p2 = tx.text_frame.add_paragraph()
        p2.text = subtitle
        p2.font.size = Pt(12); p2.font.color.rgb = RGBColor(0xD6, 0xE8, 0xF5)

def add_bullets(slide, items, left=0.8, top=1.4, width=11.5, height=5.2, size=20):
    tx = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tx.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        # support level
        level = 0
        text = item
        if item.startswith('  - '):
            level = 1; text = item[4:]
        elif item.startswith('- '):
            text = item[2:]
        p.text = text
        p.level = level
        p.font.size = Pt(size if level == 0 else size-2)
        p.font.color.rgb = MUTED
        p.space_after = Pt(8)

def add_notes(slide, text):
    notes = slide.notes_slide.notes_text_frame
    notes.text = text

def add_table(slide, headers, rows, left=0.8, top=2.0, width=11.7, col_widths=None):
    cols = len(headers)
    rcount = len(rows) + 1
    table_shape = slide.shapes.add_table(rcount, cols, Inches(left), Inches(top), Inches(width), Inches(0.4 * rcount))
    table = table_shape.table
    if col_widths:
        for i,w in enumerate(col_widths):
            table.columns[i].width = Inches(w)
    for i,h in enumerate(headers):
        cell = table.cell(0,i)
        cell.text = h
        cell.fill.solid(); cell.fill.fore_color.rgb = BRAND
        para = cell.text_frame.paragraphs[0]
        para.font.bold=True; para.font.size=Pt(13); para.font.color.rgb=WHITE; para.alignment=PP_ALIGN.CENTER
    for r,row in enumerate(rows, start=1):
        for c,val in enumerate(row):
            cell = table.cell(r,c)
            cell.text = str(val)
            para = cell.text_frame.paragraphs[0]
            para.font.size=Pt(12); para.font.color.rgb=MUTED; para.alignment=PP_ALIGN.CENTER
            if r % 2 == 0:
                cell.fill.solid(); cell.fill.fore_color.rgb = RGBColor(0xEB, 0xF3, 0xFB)

# 1 Title
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, BRAND)
tx = slide.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(11), Inches(1.2))
p=tx.text_frame.paragraphs[0]
p.text='Aerodynamic Noise Prediction with Neural Networks'
p.font.size=Pt(38); p.font.bold=True; p.font.color.rgb=WHITE
p2=tx.text_frame.add_paragraph(); p2.text='Deep Learning Project 2 — NASA Airfoil Self-Noise Dataset (UCI)'
p2.font.size=Pt(20); p2.font.color.rgb=RGBColor(0xD6,0xE8,0xF5); p2.space_before=Pt(10)
p3=tx.text_frame.add_paragraph(); p3.text='Abhinay Sambherao (100008187)  |  9 December 2026'
p3.font.size=Pt(16); p3.font.color.rgb=RGBColor(0xD6,0xE8,0xF5); p3.space_before=Pt(18)
add_notes(slide, "Hello everyone. I'm Abhinay Sambherao. This project predicts airfoil self-noise (sound pressure level in dB) from experimental conditions, and the main question is not just can we fit a model, but can we trust the workflow and is deep learning actually justified over strong classical baselines.")

# 2 Problem and dataset
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide); add_title_bar(slide,'1. Problem and Dataset')
add_bullets(slide, [
    'Task: supervised regression — predict scaled sound pressure level (SPL, dB).',
    'Dataset: NASA Airfoil Self-Noise (UCI) — 1,503 observations, 5 inputs, 1 target.',
    'Inputs: frequency (Hz), angle of attack (°), chord length (m), free-stream velocity (m/s), suction-side displacement thickness (m).',
    'Why it matters: fast SPL estimates can support aerodynamic design screening before expensive wind-tunnel/CFD cycles.',
    'Goal: trustworthy, reproducible workflow — not just lowest error. Compare neural networks against classical ML baselines.',
], size=20)
add_notes(slide, "The dataset comes from NASA airfoil experiments. We have five physical inputs and one continuous target, sound pressure level in decibels. The goal is to predict SPL accurately enough for design screening, but the real goal of the project is to build a trustworthy workflow: understand the data, set baselines, sanity-check the pipeline, then develop neural networks systematically.")

# 3 Data understanding and split
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide); add_title_bar(slide,'2. Data Understanding and Split (Task 1)')
add_bullets(slide, [
    'Audit: no missing values, no duplicate rows. Features have very different scales (frequency up to 20,000 vs thickness ~0.003).',
    'Target: roughly symmetric (103–141 dB). No transform — dB is already interpretable.',
    'Key finding: 1,503 rows but only 106 unique physical configurations (same setup measured at multiple frequencies).',
    'Split decision: configuration-group split (70/15/15) — all frequencies of one configuration stay in the same partition.',
    '  - Prevents leakage: random row split would let the model “see” the same setup in train and test.',
    '  - Harder but honest: tests generalisation to unseen experimental conditions.',
    'Preprocessing: StandardScaler fit on training data only; same partitions for every model.',
], size=18)
add_notes(slide, "The most important data decision was the split. There are 1503 rows but only 106 unique physical configurations; each configuration appears many times at different frequencies. If we split randomly by row, the same setup leaks into test and inflates scores. So I split by configuration group: 70/15/15. That makes the task harder but honest. I also kept the target in dB units, and fit the scaler on training data only.")

# 4 Baselines
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide); add_title_bar(slide,'3. Baselines (Tasks 2–3)')
add_table(slide,
    ['Model', 'Val MAE (dB)', 'Val RMSE (dB)', 'Val R²', 'Notes'],
    [
        ['Mean predictor', '5.51', '6.53', '-0.13', 'Naive floor (train mean)'],
        ['Median predictor', '5.25', '6.34', '-0.07', 'Naive floor (train median)'],
        ['Ridge regression', '3.35', '4.22', '0.53', 'Linear, scaled inputs'],
        ['Random Forest', '1.83', '2.54', '0.83', 'Nonlinear tree ensemble'],
        ['Gradient Boosting', '1.92', '2.45', '0.84', 'Best classical baseline (val)'],
    ],
    left=0.8, top=1.7, width=11.7)
tx = slide.shapes.add_textbox(Inches(0.8), Inches(4.7), Inches(11.5), Inches(1.8))
tf=tx.text_frame; p=tf.paragraphs[0]
p.text='Takeaway: nonlinear models matter (Ridge much worse than trees). The mean/median baseline sets the floor. Deep learning is worth testing, but must beat/justify itself against strong tree baselines.'
p.font.size=Pt(18); p.font.color.rgb=MUTED
add_notes(slide, "Before neural networks, I established baselines. Mean and median predictors give the floor — around 6.5 dB RMSE. Ridge improves to 4.2, but Random Forest and Gradient Boosting drop to about 2.5 dB. That tells us the relationship is nonlinear and trees are strong. So deep learning is worth testing, but it has a real bar to clear.")

# 5 Sanity checks
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide); add_title_bar(slide,'4. Pipeline Verification & Sanity Checks (Task 4)')
add_table(slide,
    ['Check', 'Expected', 'Observed', 'Status'],
    [
        ['Initial loss', 'Finite, sensible MSE scale', 'Initial MSE ~15,116 dB² (≈ mean(y²)); not NaN/zero', 'Pass'],
        ['Learning', 'Training loss decreases', 'Train MSE dropped from 15,533 to 14.2 in 200 epochs', 'Pass'],
        ['Tiny-batch memorisation', 'Near-zero error on 32 samples', '32-sample RMSE reached 0.73 dB after 2000 epochs', 'Pass'],
        ['Gradient flow', 'Finite, non-zero gradients', 'All parameter gradients finite and non-zero', 'Pass'],
        ['Preprocessing leakage', 'Scaler fit on train only', 'Val transformed with train mean/std; train mean≈0, std≈1', 'Pass'],
    ],
    left=0.5, top=1.6, width=12.3)
tx = slide.shapes.add_textbox(Inches(0.8), Inches(5.1), Inches(11.5), Inches(1.2))
tf=tx.text_frame; p=tf.paragraphs[0]
p.text='These checks caught the common failure modes before expensive tuning: wrong loss scale, broken optimisation, data leakage.'
p.font.size=Pt(18); p.font.color.rgb=MUTED
add_notes(slide, "Before tuning architectures, I verified the pipeline. Initial loss was on the right scale. The model learned. It could almost memorise a 32-sample batch, which proves optimisation works. Gradients were flowing. And I confirmed the scaler was fit only on training data. This is the step that makes later experiments trustworthy.")

# 6 NN development
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide); add_title_bar(slide,'5. Neural Network Development (Task 5)')
add_bullets(slide, [
    'Setup: dense MLP, standardised inputs, raw dB target, ReLU, Adam, MSE loss, early stopping (patience 80), val RMSE for selection.',
    'Experiments (8): baseline [64,64]; smaller/larger capacity; dropout; L2; dropout+L2; lr 3e-4; lr 1e-2.',
    'What mattered: capacity + learning rate. Regularisation had modest effect (early stopping already controlled overfitting).',
    'Best NN (by validation): [128,128,64], lr=0.01, no dropout, no L2 — Val RMSE 1.86 dB, MAE 1.46 dB, R² 0.91.',
    'Interpretation: NN learned nonlinear structure clearly better than Ridge; gain comes from systematic tuning, not random search.',
], size=18)
add_notes(slide, "I used a dense MLP with ReLU and Adam, trained with MSE. I ran 8 controlled experiments changing one factor at a time: size, dropout, weight decay, and learning rate. The larger network with a slightly higher learning rate did best on validation, with RMSE 1.86 dB. Regularisation had modest effect because early stopping already helped. The key is that each change had a reason and I compared on the same validation split.")

# 7 Final evaluation
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide); add_title_bar(slide,'6. Final Test Evaluation (Task 6)')
add_table(slide,
    ['Model', 'Test MAE (dB)', 'Test RMSE (dB)', 'Test MSE (dB²)', 'Test R²'],
    [
        ['Mean predictor', '5.68', '7.00', '49.02', '-0.03'],
        ['Median predictor', '5.72', '7.15', '51.12', '-0.08'],
        ['Ridge regression', '3.38', '4.24', '17.94', '0.62'],
        ['Random Forest', '2.28', '3.25', '10.56', '0.78'],
        ['Gradient Boosting', '2.39', '3.15', '9.94', '0.79'],
        ['Best NN (128-128-64)', '2.11', '2.86', '8.17', '0.83'],
    ],
    left=0.7, top=1.7, width=12.0)
tx = slide.shapes.add_textbox(Inches(0.8), Inches(4.8), Inches(11.5), Inches(1.5))
tf=tx.text_frame; p=tf.paragraphs[0]
p.text='NN is best on this held-out test split, but the margin over Gradient Boosting is modest (~0.3 dB RMSE). One grouped split means small differences should not be over-claimed.'
p.font.size=Pt(18); p.font.color.rgb=MUTED
add_notes(slide, "On the held-out test set, used once, the neural network is best: MAE 2.11 dB, RMSE 2.86 dB, R2 0.83. It beats the mean baseline by a lot and beats Ridge clearly. It also slightly beats Gradient Boosting and Random Forest. But the margin is modest, about 0.3 dB RMSE. This is one grouped split, so I would not claim a dramatic victory — the honest result is that NN is competitive and slightly better here.")

# 8 Error analysis
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide); add_title_bar(slide,'7. Error Analysis (Task 7)')
add_bullets(slide, [
    'Residuals centred near zero — no major global bias; errors vary by condition.',
    'Harder regions: some frequency/configuration combinations with sparse similar training examples (unseen-configuration test makes this visible).',
    'NN and Gradient Boosting show similar error patterns → part of remaining error is data/noise limitation, not just model choice.',
    'Model captures the main nonlinear trend (higher frequency → lower SPL) but misses some local condition-specific behaviour.',
    'Practical meaning: ~2–3 dB typical error is useful for screening/ranking designs, not for certification-grade noise guarantees.',
], size=18)
add_notes(slide, "The residual plots show no strong global bias. Errors are larger in some experimental conditions, especially where the grouped test set contains configurations unlike the training ones. Both NN and Gradient Boosting make similar mistakes in some regions, which suggests data coverage and noise are part of the limit. In practice, a 2 to 3 dB error is useful for comparing designs, not for certification.")

# 9 Deployment
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide); add_title_bar(slide,'8. Deployment and Monitoring (Task 8)')
add_bullets(slide, [
    'Use case: decision support for early aerodynamic design screening (not certification).',
    'Package scaler + model weights + input validation; enforce training-range checks and out-of-domain warnings.',
    'Acceptable error: ~2–3 dB for screening; unacceptable as sole evidence for safety/noise compliance.',
    'Monitor: input drift, prediction drift, ground-truth MAE/RMSE when new measurements arrive.',
    'Retrain when drift/error grows or new regimes appear; validate against baselines before promotion.',
    'Fallback: wind-tunnel measurements / validated CFD/engineering methods for critical decisions.',
], size=18)
add_notes(slide, "For deployment, I would use this only as a screening tool. The package would include the scaler, weights, and input-range checks. I would log predictions, monitor input and output drift, and compare with new measurements when they arrive. If performance degrades or the operating regime changes, retrain and revalidate against baselines. For critical decisions, fall back to physical experiments or validated engineering methods.")

# 10 Reflection
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide); add_title_bar(slide,'9. Reflection and Key Lessons')
add_bullets(slide, [
    'Was DL justified? Partly — best test RMSE here, but margin over Gradient Boosting is modest. DL is competitive, not automatic magic.',
    'Biggest impact decisions: grouped split (no leakage), baselines first, sanity checks, scaler fit on train only, untouched test set.',
    'Function approximation view: learned nonlinear mapping from experimental conditions to SPL; remaining error = model + data noise/coverage.',
    'Next steps: repeated grouped CV, uncertainty quantification, log-frequency features, external validation on new airfoil setups.',
    'Takeaway: a trustworthy prediction process is more valuable than a slightly better model with unknown behaviour.',
], size=18)
add_notes(slide, "My conclusion is that deep learning was partly justified. It gave the best test score, but only slightly better than Gradient Boosting. The biggest impact was not the network architecture — it was the disciplined process: grouped split, baselines, sanity checks, and honest evaluation. The main lesson is the one from the brief: a trustworthy process matters more than a slightly better number.")

out = Path('slides/airfoil_dl_presentation.pptx')
out.parent.mkdir(parents=True, exist_ok=True)
prs.save(out)
print('saved', out)
