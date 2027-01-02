
int FUN_0e081bce(int param_1,undefined4 param_2,int param_3)

{
  char cVar1;
  uint uVar2;
  uint uVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  int extraout_r2;
  int extraout_r2_00;
  int iVar7;
  uint uVar8;
  code *pcVar9;
  char *pcVar10;
  undefined4 uVar11;
  int *piVar12;
  uint uVar13;
  int *piVar14;
  uint uVar15;
  uint uVar16;
  int local_54;
  undefined2 local_32;
  uint local_30;
  uint local_2c [2];
  
  uVar13 = 0;
  iVar7 = *(int *)(param_3 + 4);
  piVar12 = *(int **)(param_3 + 0xc);
  local_30 = 0;
  local_54 = 0;
  while( true ) {
    if (piVar12 == (int *)0x0) {
      uVar8 = local_54 + 9U & 0xffff;
      *(char *)(iVar7 + 2) = (char)uVar8;
      *(char *)(iVar7 + 3) = (char)(uVar8 >> 8);
      *(char *)(iVar7 + 4) = (char)uVar13;
      piVar12 = *(int **)(param_3 + 0xc);
      while( true ) {
        if (piVar12 == (int *)0x0) {
          return 0;
        }
        piVar12[2] = piVar12[3];
        iVar7 = FUN_0e081b42(&local_30,piVar12 + 3);
        if (iVar7 != 0) break;
        piVar12 = (int *)*piVar12;
      }
      return iVar7;
    }
    local_2c[0] = 0;
    pcVar9 = *(code **)(*(int *)(piVar12[1] + 8) + 0x30);
    if ((pcVar9 != (code *)0x0) && (iVar4 = (*pcVar9)(piVar12[1],param_2), iVar4 != 0)) break;
LAB_0e081d3a:
    pcVar9 = *(code **)(*(int *)(piVar12[1] + 8) + 0x28);
    if (pcVar9 == (code *)0x0) {
      return -0x86;
    }
    iVar4 = (*pcVar9)();
    if (iVar4 != 0) {
      return iVar4;
    }
    iVar4 = FUN_0e08200c(piVar12[1],param_2);
    local_54 = local_54 + iVar4;
    piVar12 = (int *)*piVar12;
  }
  piVar12[3] = 0;
  piVar12[4] = 0;
  piVar14 = (int *)(iVar4 + -4);
  uVar8 = uVar13;
LAB_0e081c2c:
  while( true ) {
    piVar14 = piVar14 + 1;
    pcVar10 = (char *)*piVar14;
    if ((pcVar10 == (char *)0x0) || (*pcVar10 == '\0')) break;
    cVar1 = (char)uVar8;
    if (pcVar10[1] == '\v') {
      pcVar10[2] = cVar1;
    }
    iVar4 = *piVar14;
    if (*(char *)(iVar4 + 1) == '\x04') {
      piVar12[3] = piVar12[3] | local_2c[0];
      if (*(char *)(iVar4 + 3) == '\0') {
        *(char *)(iVar4 + 2) = cVar1;
        piVar12[4] = piVar12[4] | 1 << uVar8;
        uVar8 = uVar8 + 1 & 0xff;
      }
      else {
        *(char *)(iVar4 + 2) = cVar1 + -1;
        FUN_0e081b42(&local_30,local_2c);
      }
      local_2c[0] = 0;
    }
    iVar4 = *piVar14;
    if (*(char *)(iVar4 + 1) == '\x05') {
      uVar16 = 1;
      uVar11 = *(undefined4 *)(param_1 + 0x18);
      do {
        uVar2 = local_30;
        local_32 = *(undefined2 *)(iVar4 + 4);
        uVar15 = uVar16 & 0xff;
        if (*(char *)(iVar4 + 2) < '\0') {
          uVar15 = uVar15 | 0x80;
        }
        iVar5 = FUN_0e081b30(local_30,uVar15);
        uVar3 = local_2c[0];
        iVar6 = extraout_r2;
        if (iVar5 == 0) {
          iVar5 = FUN_0e081b30(local_2c[0],uVar15);
          iVar6 = extraout_r2_00;
          if ((iVar5 == 0) &&
             (iVar6 = FUN_0e0829b0(uVar11,uVar15,*(undefined1 *)(iVar4 + 3),&local_32,
                                   *(undefined1 *)(iVar4 + 6)), iVar6 == 0)) goto code_r0x0e081ce2;
        }
        uVar16 = uVar16 + 1;
        if (uVar16 == 0x10) {
          return iVar6;
        }
      } while( true );
    }
  }
  if (uVar8 <= uVar13) {
    return -0x16;
  }
  piVar12[3] = piVar12[3] | local_2c[0];
  uVar13 = uVar8;
  goto LAB_0e081d3a;
code_r0x0e081ce2:
  uVar16 = uVar15;
  if ((uVar15 & 0x80) != 0) {
    uVar16 = (uVar15 & 0xffffff7f) + 0x10;
  }
  local_2c[0] = uVar3 | 1 << uVar16;
  local_30 = uVar2 | 1 << uVar16;
  *(char *)(iVar4 + 2) = (char)uVar15;
  *(undefined2 *)(iVar4 + 4) = local_32;
  goto LAB_0e081c2c;
}

