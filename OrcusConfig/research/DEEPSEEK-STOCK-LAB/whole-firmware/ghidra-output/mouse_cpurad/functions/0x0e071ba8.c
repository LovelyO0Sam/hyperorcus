
void FUN_0e071ba8(void)

{
  byte bVar1;
  char cVar2;
  undefined1 uVar3;
  undefined1 uVar4;
  int iVar5;
  int iVar6;
  undefined4 *puVar7;
  undefined1 uVar8;
  uint extraout_r2;
  undefined4 *puVar9;
  undefined4 *puVar10;
  undefined4 *puVar11;
  undefined4 in_r3;
  int iVar12;
  undefined4 *puVar13;
  uint uVar14;
  
  puVar10 = DAT_0e071db0;
  iVar5 = DAT_0e071dac;
  puVar7 = DAT_0e071da4;
  bVar1 = *(byte *)((int)DAT_0e071da4 + 5);
  if (bVar1 < 4) {
    switch(bVar1) {
    case 1:
      if (*(byte *)((int)DAT_0e071da4 + 6) != 0) {
        puVar11 = DAT_0e071dc0 + 3;
        puVar7 = DAT_0e071dc0;
        puVar10 = (undefined4 *)((*(byte *)((int)DAT_0e071da4 + 6) - 1) * 0xe9 + DAT_0e071dc4);
        do {
          puVar13 = puVar10;
          puVar9 = puVar7;
          puVar7 = puVar9 + 1;
          *puVar13 = *puVar9;
          puVar10 = puVar13 + 1;
        } while (puVar7 != puVar11);
        *(undefined2 *)(puVar13 + 1) = *(undefined2 *)puVar7;
        uVar14 = (uint)*(byte *)((int)puVar9 + 6);
        *(byte *)((int)puVar13 + 6) = *(byte *)((int)puVar9 + 6);
        goto LAB_0e071c4c;
      }
      break;
    case 2:
      if (*(byte *)((int)DAT_0e071da4 + 6) != 0) {
        *(undefined1 *)((*(byte *)((int)DAT_0e071da4 + 6) - 1) * 0xe9 + DAT_0e071dac + 0xd) =
             *(undefined1 *)(DAT_0e071da4 + 2);
        if ((*DAT_0e071da8 != '\0') && (*DAT_0e071db4 != '\0')) {
          *DAT_0e071db8 = 1;
          *DAT_0e071dbc = 0;
        }
        iVar5 = (uint)*(byte *)(iVar5 + 4) * 0xe9 + iVar5;
LAB_0e071c46:
        FUN_0e06c8e4(iVar5 + 0x1d);
        uVar14 = extraout_r2;
LAB_0e071c4c:
        FUN_0e0737f4(8,0,uVar14,in_r3);
        return;
      }
      break;
    case 3:
      uVar8 = *(undefined1 *)((int)DAT_0e071da4 + 7);
      *DAT_0e071dc8 = 1;
      iVar5 = DAT_0e071dcc;
      uVar3 = *(undefined1 *)(puVar7 + 2);
      uVar4 = *(undefined1 *)((int)puVar7 + 6);
      *(undefined1 *)(DAT_0e071dcc + 6) = uVar8;
      *(undefined1 *)(iVar5 + 5) = uVar4;
      *(undefined1 *)(iVar5 + 7) = uVar3;
      return;
    default:
      if (*(byte *)((int)DAT_0e071da4 + 6) != 0) {
        uVar14 = (uint)*(byte *)((int)DAT_0e071da4 + 7);
        uVar8 = *(undefined1 *)((int)DAT_0e071da4 + 9);
        bVar1 = *(byte *)((int)DAT_0e071da4 + 10);
        iVar12 = (*(byte *)((int)DAT_0e071da4 + 6) - 1) * 0xe9;
        cVar2 = *DAT_0e071da8;
        if (uVar14 == 0xff) {
          iVar6 = DAT_0e071dac + iVar12;
          *(undefined1 *)(iVar6 + 0x1d) = *(undefined1 *)(DAT_0e071da4 + 2);
          *(undefined1 *)(iVar6 + 0x1e) = uVar8;
          *(ushort *)(iVar6 + 0x1f) = (ushort)bVar1;
          puVar7 = puVar10 + -5;
          puVar11 = (undefined4 *)(iVar12 + 0x22 + iVar5);
          do {
            puVar9 = puVar7 + 1;
            puVar13 = puVar11 + 1;
            *puVar11 = *puVar7;
            puVar7 = puVar9;
            puVar11 = puVar13;
          } while (puVar9 != puVar10);
          *(undefined1 *)puVar13 = *(undefined1 *)puVar9;
          if ((cVar2 != '\0') && (*DAT_0e071db4 != '\0')) {
            *DAT_0e071db8 = 1;
            *DAT_0e071dbc = 0;
          }
          iVar5 = (uint)*(byte *)(iVar5 + 4) * 0xe9 + iVar5;
        }
        else {
          iVar6 = uVar14 * 0x1a + iVar12 + DAT_0e071dac;
          *(undefined1 *)(iVar6 + 0x1d) = *(undefined1 *)(DAT_0e071da4 + 2);
          *(undefined1 *)(iVar6 + 0x1e) = uVar8;
          *(ushort *)(iVar6 + 0x1f) = (ushort)bVar1;
          puVar7 = puVar10 + -5;
          puVar11 = (undefined4 *)(uVar14 * 0x1a + iVar12 + 0x22 + iVar5);
          do {
            puVar9 = puVar7 + 1;
            puVar13 = puVar11 + 1;
            *puVar11 = *puVar7;
            puVar7 = puVar9;
            puVar11 = puVar13;
          } while (puVar9 != puVar10);
          *(undefined1 *)puVar13 = *(undefined1 *)puVar9;
          if ((cVar2 != '\0') && (*DAT_0e071db4 != '\0')) {
            *DAT_0e071db8 = 1;
            *DAT_0e071dbc = 0;
          }
          iVar5 = (uint)*(byte *)(iVar5 + 4) * 0xe9 + iVar5;
        }
        goto LAB_0e071c46;
      }
    }
  }
  else if (bVar1 == 0x81) {
    if (*(byte *)((int)DAT_0e071da4 + 6) != 0) {
      puVar11 = (undefined4 *)((*(byte *)((int)DAT_0e071da4 + 6) - 1) * 0xe9 + DAT_0e071dc4);
      puVar7 = puVar11;
      puVar10 = (undefined4 *)((int)DAT_0e071da4 + 7);
      do {
        puVar13 = puVar10;
        puVar9 = puVar7;
        puVar7 = puVar9 + 1;
        *puVar13 = *puVar9;
        puVar10 = puVar13 + 1;
      } while (puVar7 != puVar11 + 3);
      *(undefined2 *)(puVar13 + 1) = *(undefined2 *)puVar7;
      *(undefined1 *)((int)puVar13 + 6) = *(undefined1 *)((int)puVar9 + 6);
      return;
    }
  }
  else if (bVar1 == 0x82) {
    if (*(byte *)((int)DAT_0e071da4 + 6) != 0) {
      *(undefined1 *)(DAT_0e071da4 + 2) =
           *(undefined1 *)((*(byte *)((int)DAT_0e071da4 + 6) - 1) * 0xe9 + DAT_0e071dac + 0xd);
      *(undefined1 *)((int)puVar7 + 3) = 3;
      return;
    }
  }
  else {
    if (bVar1 != 0x80) {
      uVar8 = 0xa3;
      goto LAB_0e071c9c;
    }
    if (*(byte *)((int)DAT_0e071da4 + 6) != 0) {
      iVar6 = (*(byte *)((int)DAT_0e071da4 + 6) - 1) * 0xe9;
      bVar1 = *(byte *)((int)DAT_0e071da4 + 7);
      iVar12 = (uint)bVar1 * 0x1a + iVar6 + DAT_0e071dac;
      *(undefined1 *)(DAT_0e071da4 + 2) = *(undefined1 *)(iVar12 + 0x1d);
      *(undefined1 *)((int)puVar7 + 9) = *(undefined1 *)(iVar12 + 0x1e);
      puVar9 = (undefined4 *)((uint)bVar1 * 0x1a + iVar6 + 0x22 + iVar5);
      *(char *)((int)puVar7 + 10) = (char)*(undefined2 *)(iVar12 + 0x1f);
      puVar10 = puVar9;
      puVar11 = (undefined4 *)((int)puVar7 + 0xb);
      do {
        puVar13 = puVar10 + 1;
        puVar7 = puVar11 + 1;
        *puVar11 = *puVar10;
        puVar10 = puVar13;
        puVar11 = puVar7;
      } while (puVar13 != puVar9 + 5);
      uVar8 = *(undefined1 *)puVar13;
      goto LAB_0e071c9c;
    }
  }
  uVar8 = 0xa2;
LAB_0e071c9c:
  *(undefined1 *)puVar7 = uVar8;
  return;
}

