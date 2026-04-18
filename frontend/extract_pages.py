import re
import os

with open('index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

in_transition = False
current_state = None
content = []

if not os.path.exists('pages'):
    os.makedirs('pages')

for line in lines:
    if '<transition' in line:
        in_transition = True
        continue
    
    if in_transition and '</transition>' in line:
        in_transition = False
        if current_state and content:
            # write final state
            content.pop() # remove last div close
            with open(f'pages/{current_state}.html', 'w', encoding='utf-8') as out:
                out.write("".join(content))
        break

    if in_transition:
        match = re.search(r'v-if="state === \'([^\']+)\'"|v-else-if="state === \'([^\']+)\'"', line)
        if match:
            if current_state and content:
                # The line before this might be `</div>` belonging to previous component.
                # Actually, wait, let's pop the last `</div>`.
                while content and '</div>' not in content[-1]:
                    content.pop()
                if content: content.pop() # pop the </div>
                
                with open(f'pages/{current_state}.html', 'w', encoding='utf-8') as out:
                    # Strip empty lines at start/end
                    out_text = "".join(content)
                    out.write(out_text.strip() + "\n")
            
            state = match.group(1) or match.group(2)
            current_state = state
            content = []
            
            # The current line starts `<div v-else-if...`. We want the INNER HTML, 
            # so we skip this root div line, but we need to supply a root wrapper if we want, OR we keep the root div!
            # Wait, Vue components MUST have a root element anyway!
            # Keeping the root div is PERFECT. We just need to strip the `v-if="state === 'xx'"` from it so it doesn't break.
            clean_line = re.sub(r'v-if="state === \'[^\']+\'" key="[^\"]+"', '', line)
            clean_line = re.sub(r'v-else-if="state === \'[^\']+\'" key="[^\"]+"', '', clean_line)
            content.append(clean_line)
        else:
            if current_state:
                content.append(line)

print("Pages extracted!")
