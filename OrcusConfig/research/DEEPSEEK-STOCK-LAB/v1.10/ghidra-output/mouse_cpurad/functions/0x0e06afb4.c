
void FUN_0e06afb4(void)

{
  char cVar1;
  undefined2 uVar2;
  undefined2 uVar3;
  char cVar4;
  char *pcVar5;
  byte *pbVar6;
  undefined2 *puVar7;
  int iVar8;
  uint uVar9;
  uint uVar10;
  int iVar11;
  undefined4 *puVar12;
  code *pcVar13;
  
  pbVar6 = DAT_0e06b130;
  pcVar5 = DAT_0e06b12c;
  if (*DAT_0e06b12c == '\0') {
    return;
  }
  cVar1 = DAT_0e06b12c[1];
  if (cVar1 == '\x04') {
    iVar8 = FUN_0e06fff0();
    if (iVar8 == 1) {
      pcVar5[1] = '\0';
      pcVar5[3] = '\0';
      pcVar5[4] = '\0';
      thunk_EXT_FUN_230008a8();
      FUN_0e06f218();
      return;
    }
    return;
  }
  if (cVar1 == '\x03') {
    if (DAT_0e06b130[1] + 1 < (uint)*DAT_0e06b130) {
      uVar10 = DAT_0e06b130[1] + 1 & 0xff;
    }
    else {
      uVar10 = 0;
    }
    DAT_0e06b130[1] = (byte)uVar10;
    puVar7 = DAT_0e06b134;
    uVar2 = *(undefined2 *)(pbVar6 + uVar10 * 4 + 2);
    *DAT_0e06b134 = uVar2;
    iVar8 = DAT_0e06b138;
    uVar3 = *(undefined2 *)(pbVar6 + uVar10 * 4 + 4);
    puVar7[1] = uVar3;
    iVar8 = (uint)*(byte *)(iVar8 + 4) * 0xe9 + iVar8;
    *(byte *)(iVar8 + 0x40) = (byte)uVar10;
    *(undefined2 *)(iVar8 + 0x37) = uVar2;
    *(undefined2 *)(iVar8 + 0x39) = uVar3;
    *(undefined1 *)(iVar8 + 0x5e) = 0;
    FUN_0e068c18();
    FUN_0e07381c(8,0xff);
    FUN_0e070254(1);
    puVar12 = DAT_0e06b13c;
    *(undefined1 *)((int)DAT_0e06b13c + 9) = 1;
    *puVar12 = 0;
    *(undefined1 *)(puVar12 + 2) = 0;
    *(undefined2 *)(puVar12 + 1) = 0;
    goto LAB_0e06b042;
  }
  if (cVar1 == '\x02') {
    if ((*DAT_0e06b140 != '\0') || (iVar8 = FUN_0e06fff0(), iVar8 == 1)) {
      iVar8 = DAT_0e06b148;
      uVar9 = (uint)*(byte *)(DAT_0e06b138 + 4);
      uVar10 = 2;
      if (*(byte *)(DAT_0e06b144 + uVar9) - 2 < 4) {
        uVar10 = (uint)(byte)(*(byte *)(DAT_0e06b144 + uVar9) + 1);
      }
      iVar11 = uVar9 * 0xe9 + DAT_0e06b138;
      *(char *)(DAT_0e06b144 + uVar9) = (char)uVar10;
      *(undefined1 *)(iVar11 + 0x55) = *(undefined1 *)(iVar8 + uVar10);
      FUN_0e06ffb8(5);
      FUN_0e07381c(8,0);
    }
    puVar12 = DAT_0e06b14c;
  }
  else {
    if (cVar1 != '\x01') {
      return;
    }
    iVar8 = *(int *)(DAT_0e06b150 + 4);
    if (iVar8 != 0) {
      cVar4 = *(char *)((uint)*(byte *)(DAT_0e06b138 + 4) * 0xe9 + DAT_0e06b138 + 0x5b);
      cVar1 = *DAT_0e06b150;
      if (*DAT_0e06b154 == cVar4) {
LAB_0e06b0d4:
        iVar11 = 0;
        if (cVar1 == '\x01') {
LAB_0e06b0dc:
          iVar11 = iVar11 + 1;
        }
        else {
LAB_0e06b0ec:
          if (cVar1 == '\x02') {
            iVar11 = iVar11 + 1;
          }
        }
      }
      else {
        if (DAT_0e06b154[1] != cVar4) {
          if (DAT_0e06b154[2] != cVar4) goto LAB_0e06b0d4;
          if (cVar1 != '\x01') {
            iVar11 = (uint)(cVar1 != '\x02') << 1;
            goto LAB_0e06b0f0;
          }
          iVar11 = 2;
          goto LAB_0e06b0dc;
        }
        iVar11 = 1;
        if (cVar1 != '\x01') goto LAB_0e06b0ec;
        iVar11 = 0;
      }
LAB_0e06b0f0:
      *(char *)((uint)*(byte *)(DAT_0e06b138 + 4) * 0xe9 + DAT_0e06b138 + 0x5b) =
           DAT_0e06b154[iVar11];
      pcVar13 = *(code **)(iVar8 + 0x1b);
      if (pcVar13 != (code *)0x0) {
        (*pcVar13)();
      }
      FUN_0e07381c(8,0xff);
      FUN_0e070254(7);
    }
    puVar12 = DAT_0e06b158;
  }
  *(undefined1 *)((int)puVar12 + 9) = 1;
  *puVar12 = 0;
  *(undefined2 *)(puVar12 + 1) = 0;
LAB_0e06b042:
  *(undefined1 *)((int)puVar12 + 7) = 1;
  iVar8 = FUN_0e06fff0();
  if (iVar8 == 1) {
    FUN_0e06d69c();
    return;
  }
  return;
}

