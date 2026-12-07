/* ==============================
 * 📬 Telegram: @Abolfazl_rwm — ⚠️ استفاده، ویرایش و بازنشر فقط با ذکر منبع مجاز است؛ حذف این اعتبار اجازه نمی‌شود.
 * Use, edit and redistribute only with attribution to @Abolfazl_rwm.
 * ============================== */

#include <stdio.h>
#include <string.h>

static int read_line(char *out, size_t capacity) {
    size_t count = 0;
    int ch;
    while ((ch = getchar()) != '\n' && ch != EOF) {
        if (count + 1 >= capacity || ch == 0) return 0;
        out[count++] = (char)ch;
    }
    if (ferror(stdin) || (ch == EOF && count == 0)) return 0;
    if (count && out[count - 1] == '\r') --count;
    out[count] = '\0';
    return 1;
}

int main(void) {
    char str1[100], str2[100];
    printf("Enter the first string: ");
    if (!read_line(str1, sizeof str1)) goto invalid_input;
    printf("Enter the second string: ");
    if (!read_line(str2, sizeof str2)) goto invalid_input;
    puts(strstr(str1, str2) ? "YES" : "NO");
    return 0;

invalid_input:
    fputs("Expected two lines of at most 99 bytes each.\n", stderr);
    return 1;
}
