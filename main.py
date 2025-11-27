import pygame
import ipywidgets as widgets
from IPython.display import display, Image
import io
import os
import re
import math

def format_time(minutes):
    h = minutes // 60
    m = minutes % 60
    if h > 0:
        if m % 10 != 0:
             m = (m // 10) * 10
        return f"{h}시간 {m}분"

    if m % 10 != 0:
        m = (m // 10) * 10

    return f"{m}분"

def solve_knapsack_10min(subjects, total_minutes):
    total_units = int(round(total_minutes / 10))
    n = len(subjects)
    dp = [[0] * (total_units + 1) for _ in range(n + 1)]

    items = []
    for name, mins, imp in subjects:
        unit_cost = max(1, int(round(mins / 10)))
        items.append({'name': name, 'cost': unit_cost, 'imp': imp})

    for i in range(1, n + 1):
        item = items[i-1]
        cost = item['cost']
        value = item['imp']

        for w in range(1, total_units + 1):
            if cost <= w:
                dp[i][w] = max(dp[i-1][w], dp[i-1][w-cost] + value)
            else:
                dp[i][w] = dp[i-1][w]

    selected = []
    res = dp[n][total_units]
    w = total_units

    for i in range(n, 0, -1):
        if res <= 0: break
        if res == dp[i-1][w]:
            continue
        else:
            item = items[i-1]
            final_minutes = item['cost'] * 10
            selected.append({'name': item['name'], 'time_str': format_time(final_minutes), 'imp': item['imp']})
            res -= item['imp']
            w -= item['cost']

    return dp[n][total_units], selected

def allocate_time_proportionally_10min(subjects, total_minutes):
    total_imp = sum(s[2] for s in subjects)
    if total_imp == 0: return 0, []

    total_units = int(round(total_minutes / 10))

    allocated_list = []
    current_unit_sum = 0

    temp_items = []
    for name, _, imp in subjects:
        ratio = imp / total_imp
        units = int(round(ratio * total_units))

        units = max(1, units)

        temp_items.append({'name': name, 'units': units, 'imp': imp})
        current_unit_sum += units

    diff = total_units - current_unit_sum

    temp_items.sort(key=lambda x: x['imp'], reverse=True)

    if diff != 0 and temp_items:
        if temp_items[0]['units'] + diff >= 1:
            temp_items[0]['units'] += diff

    final_list = []
    final_score = 0

    for item in temp_items:
        if item['units'] > 0:
            minutes = item['units'] * 10
            final_list.append({
                'name': item['name'],
                'time_str': format_time(minutes),
                'imp': item['imp']
            })
            final_score += item['imp']

    return final_score, final_list

def render_result_image(total_minutes, max_score, selected_subjects, mode_text):
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()

    W, H = 800, 1500
    screen = pygame.display.set_mode((W, H))

    WHITE = (255, 255, 255)
    HEADER_COLOR = (72, 187, 120) if "자동" in mode_text else (66, 153, 225)
    TEXT_COLOR = (45, 55, 72)
    CARD_BG = (247, 250, 252)
    BORDER = (226, 232, 240)

    try:
        title_font = pygame.font.Font(font_path, 32)
        sub_font = pygame.font.Font(font_path, 20)
        detail_font = pygame.font.Font(font_path, 18)
    except:
        title_font = pygame.font.SysFont("dejavusans", 32)
        sub_font = pygame.font.SysFont("dejavusans", 20)
        detail_font = pygame.font.SysFont("dejavusans", 18)

    screen.fill(WHITE)

    header_rect = pygame.Rect(0, 0, W, 100)
    pygame.draw.rect(screen, HEADER_COLOR, header_rect)

    title_surf = title_font.render("최적의 학습 플래너", True, WHITE)
    mode_surf = sub_font.render(f"[{mode_text}]", True, (240, 240, 240))

    screen.blit(title_surf, (W//2 - title_surf.get_width()//2, 25))
    screen.blit(mode_surf, (W//2 - mode_surf.get_width()//2, 70))

    summary_text = f"총 가용 시간: {format_time(total_minutes)}  총 중요도: {max_score}"
    summary_surf = sub_font.render(summary_text, True, TEXT_COLOR)
    screen.blit(summary_surf, (W//2 - summary_surf.get_width()//2, 120))
    pygame.draw.line(screen, BORDER, (50, 150), (W-50, 150), 2)

    start_y = 170
    if not selected_subjects:
        msg = sub_font.render("조건에 맞는 과목이 없거나 시간이 부족합니다.", True, (229, 62, 62))
        screen.blit(msg, (W//2 - msg.get_width()//2, 250))

    for idx, item in enumerate(selected_subjects):
        card_rect = pygame.Rect(40, start_y, W-80, 55)
        pygame.draw.rect(screen, CARD_BG, card_rect, border_radius=10)
        pygame.draw.rect(screen, BORDER, card_rect, 2, border_radius=10)

        pygame.draw.circle(screen, HEADER_COLOR, (70, start_y + 27), 15)
        num_surf = detail_font.render(str(idx+1), True, WHITE)
        screen.blit(num_surf, (70 - num_surf.get_width()//2, start_y + 27 - num_surf.get_height()//2))

        name_surf = sub_font.render(item['name'], True, TEXT_COLOR)
        time_surf = detail_font.render(f" {item['time_str']}", True, (49, 130, 206))
        imp_surf = detail_font.render(f" {item['imp']}", True, (236, 201, 75))

        screen.blit(name_surf, (100, start_y + 15))

        screen.blit(time_surf, (W - 230, start_y + 17))
        screen.blit(imp_surf, (W - 100, start_y + 17))

        start_y += 65

    image_data = io.BytesIO()
    pygame.image.save(screen, image_data, "PNG")
    image_data.seek(0)
    return image_data

subject_list = []
out_message = widgets.Output()
out_result = widgets.Output()

def is_valid_name(name):
    return re.match(r'^[가-힣a-zA-Z0-9\s]+$', name) is not None

def is_valid_importance(imp):
    return 1 <= imp <= 10

style = {'description_width': 'initial'}

lbl_title = widgets.HTML("<h3>학습 플래너 생성기</h3>")
dd_mode = widgets.Dropdown(
    options=[('1. 시간 직접 입력 (수동)', 'manual'), ('2. 중요도 비례 배분 (자동)', 'auto')],
    value='manual',
    description='모드 선택:',
    style=style,
    layout=widgets.Layout(width='300px')
)
txt_name = widgets.Text(placeholder='과목명', layout=widgets.Layout(width='150px'))
txt_min = widgets.IntText(value=30, step=10, layout=widgets.Layout(width='80px'))
lbl_min = widgets.Label("분(min)")
txt_imp = widgets.IntText(value=10, layout=widgets.Layout(width='60px'))
lbl_imp = widgets.Label("중요도(1-10)")
btn_add = widgets.Button(description='추가', button_style='info', layout=widgets.Layout(width='80px'))
out_list = widgets.Output(layout={'border': '1px solid #ddd', 'padding': '10px', 'height': '150px', 'overflow_y': 'auto'})
txt_total_hour = widgets.FloatText(value=0.5, step=0.5, description='총 가용 시간(시간):', style=style)
lbl_total_desc = widgets.Label(value=" (예 1.5 = 1시간 30분)")
btn_calc = widgets.Button(description=' 시간표 생성 결과 보기', button_style='success', layout=widgets.Layout(width='98%'))


def update_total_time_input():
    if dd_mode.value == 'manual':
        total_minutes = sum(s[1] for s in subject_list)
        total_hours = total_minutes / 60
        txt_total_hour.value = round(total_hours, 2)
        txt_total_hour.disabled = True
    else:
        txt_total_hour.disabled = False


def update_ui_by_mode(change):
    global subject_list

    subject_list = []
    refresh_list()
    with out_message:
        out_message.clear_output()
        print("모드가 변경되어 과목 목록이 초기화되었습니다.")

    if change['new'] == 'auto':
        txt_min.disabled = True
        txt_min.value = 0
        lbl_min.value = "분 (자동)"
        txt_total_hour.disabled = False
    else:
        txt_min.disabled = False
        txt_min.value = 30
        lbl_min.value = "분(min)"
        txt_total_hour.disabled = True

    update_total_time_input()

dd_mode.observe(update_ui_by_mode, names='value')

def on_add_clicked(b):
    name = txt_name.value.strip()
    mins = txt_min.value
    imp = txt_imp.value
    mode = dd_mode.value

    with out_message:
        out_message.clear_output()

        if not is_valid_name(name) or not name:
            print("과목명은 한글 영문 숫자 공백만 허용됩니다.")
            return

        if not is_valid_importance(imp):
            print("중요도는 1부터 10까지만 입력할 수 있습니다.")
            return

        if mode == 'manual' and mins <= 0:
            print("수동 모드에서는 0분보다 큰 시간을 입력해야 합니다.")
            return

    subject_list.append((name, mins, imp))

    txt_name.value = ''
    txt_imp.value = 10
    if mode == 'manual': txt_min.value = 30

    refresh_list()
    update_total_time_input()

def refresh_list():
    out_list.clear_output()
    mode = dd_mode.value
    with out_list:
        print(f"등록된 과목 ({len(subject_list)}개):")
        for i, s in enumerate(subject_list):
            if mode == 'manual':
                t_str = f"{s[1]}분"
            else:
                t_str = "자동 배분"

            print(f"{i+1}. {s[0]} - {t_str} (중요도 {s[2]})")

def on_calc_clicked(b):
    out_result.clear_output()

    if dd_mode.value == 'manual':
        total_minutes = sum(s[1] for s in subject_list)
    else:
        total_minutes = int(txt_total_hour.value * 60)

    if total_minutes <= 0:
        with out_result: print("총 가용 시간을 올바르게 입력해주세요.")
        return

    if not subject_list:
        with out_result: print("과목을 먼저 추가해주세요.")
        return

    mode = dd_mode.value

    if mode == 'manual':
        for name, mins, imp in subject_list:
            if mins % 10 != 0:
                with out_message:
                    out_message.clear_output()
                    print(f"경고 '{name}' 과목 시간({mins}분)은 10분 단위로 올림내림 처리되어 계산됩니다.")
                break

        max_score, selected = solve_knapsack_10min(subject_list, total_minutes)
        mode_text = "수동 입력"
    else:
        max_score, selected = allocate_time_proportionally_10min(subject_list, total_minutes)
        mode_text = "중요도 비례 - 자동 배분"

    img_data = render_result_image(total_minutes, max_score, selected, mode_text)

    with out_result:
        display(Image(data=img_data.getvalue()))

btn_add.on_click(on_add_clicked)
btn_calc.on_click(on_calc_clicked)

update_total_time_input()


input_box = widgets.HBox([txt_name, txt_min, lbl_min, txt_imp, lbl_imp, btn_add], layout=widgets.Layout(align_items='center'))
total_time_box = widgets.HBox([txt_total_hour, lbl_total_desc])

ui = widgets.VBox([
    lbl_title,
    dd_mode,
    out_message,
    widgets.HTML("Step 1. 과목 추가하기"),
    input_box,
    out_list,
    widgets.HTML("Step 2. 총 시간 설정 및 생성"),
    total_time_box,
    widgets.HTML(""),
    btn_calc,
    out_result
])

display(ui)
