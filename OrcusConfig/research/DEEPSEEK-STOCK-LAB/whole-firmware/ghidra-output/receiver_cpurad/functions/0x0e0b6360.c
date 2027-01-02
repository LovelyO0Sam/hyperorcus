
uint FUN_0e0b6360(int param_1,int param_2,uint param_3)

{
  short sVar1;
  ushort uVar2;
  ushort uVar3;
  int iVar4;
  uint uVar5;
  int iVar6;
  undefined2 uVar7;
  undefined4 *puVar8;
  int extraout_r2;
  uint extraout_r2_00;
  undefined1 uVar9;
  byte bVar10;
  uint uVar11;
  undefined4 uVar12;
  int extraout_r3;
  int extraout_r3_00;
  int *piVar13;
  char cVar14;
  uint uVar15;
  int iVar16;
  int iVar17;
  byte *pbVar18;
  byte *pbVar19;
  bool bVar20;
  undefined8 uVar21;
  byte *local_6c;
  byte local_5c;
  undefined1 local_5b;
  byte abStack_58 [16];
  byte local_48 [2];
  ushort uStack_46;
  char local_44;
  undefined1 local_43;
  undefined4 local_42;
  
  uVar11 = (uint)*(byte *)(param_2 + 0x18);
  uVar15 = uVar11 & 0xffffff7f;
  iVar17 = param_1 + 0x28;
  if ((*(byte *)(param_2 + 0x18) & 0x7f) != 0) {
    return 0xfffffffb;
  }
  bVar10 = *(byte *)(param_2 + 0x19);
  if ((param_3 == 0) || (param_3 == 0xfffffff4)) {
    if ((bVar10 & 1) != 0) goto LAB_0e0b63b0;
    if (-1 < (int)((uint)bVar10 << 0x1d)) goto LAB_0e0b63c2;
    if (uVar11 == 0) goto LAB_0e0b6394;
LAB_0e0b6b7a:
    if (uVar11 == 0x80) {
      FUN_0e0b5e40(param_2);
      if (*(int *)(param_1 + 0x30) != 1) {
        return 0;
      }
      if (*(char *)(param_1 + 0x3d) == '\0') {
        return 0;
      }
      uVar15 = 0;
      if (*(char *)(param_1 + 0x29) == '\x05') {
        uVar15 = FUN_0e0bec00(*(undefined4 *)(param_1 + 0x18),(char)*(undefined2 *)(param_1 + 0x2a))
        ;
      }
      if ((*(char *)(param_1 + 0x29) == '\x03') && (*(short *)(param_1 + 0x2a) == 2)) {
        uVar15 = FUN_0e0bebc0(*(undefined4 *)(param_1 + 0x18),*(ushort *)(param_1 + 0x2c) >> 8,0);
      }
      *(undefined1 *)(param_1 + 0x3d) = 0;
      return uVar15;
    }
    goto LAB_0e0b63c2;
  }
  if ((bVar10 & 1) == 0) {
    if (param_3 != 0xffffff8f) {
      FUN_0e0b5e40(param_2);
      return param_3;
    }
    goto LAB_0e0b6394;
  }
LAB_0e0b63b0:
  if (uVar11 != 0) {
    if (-1 < (int)((uint)bVar10 << 0x1d)) goto LAB_0e0b63c2;
    goto LAB_0e0b6b7a;
  }
  if (*(ushort *)(param_2 + 0x10) < 8) goto LAB_0e0b63be;
  puVar8 = *(undefined4 **)(param_2 + 0xc);
  *(undefined4 *)(param_1 + 0x28) = *puVar8;
  *(undefined4 *)(param_1 + 0x2c) = puVar8[1];
  sVar1 = *(short *)(param_1 + 0x2e);
  if (*(int *)(param_2 + 4) == 0) goto LAB_0e0b63be;
  uVar21 = FUN_0e0beb94(iVar17);
  param_2 = (int)((ulonglong)uVar21 >> 0x20);
  if ((int)uVar21 != 0) {
    if (sVar1 != 0) {
      bVar10 = *(byte *)(extraout_r2 + 0x19);
      goto LAB_0e0b63f8;
    }
    goto LAB_0e0b63be;
  }
  bVar10 = *(byte *)(extraout_r2 + 0x19);
  if (sVar1 == 0) {
    bVar10 = bVar10 & 4;
  }
  else {
LAB_0e0b63f8:
    bVar10 = bVar10 & 2;
  }
  if (bVar10 == 0) goto LAB_0e0b63be;
  param_2 = FUN_0e0be6c6(0);
  if (param_2 == 0) goto LAB_0e0b63c2;
  iVar4 = FUN_0e0c292c();
  iVar6 = DAT_0e0b66f0;
  bVar10 = *(byte *)(param_1 + 0x28);
  *(undefined4 *)(iVar4 + DAT_0e0b66f0) = 0;
  if ((bVar10 & 0x60) != 0) {
    if ((bVar10 & 0x7f) >> 5 == 3) goto switchD_0e0b6458_caseD_2;
LAB_0e0b677e:
    uVar15 = FUN_0e0b62bc(param_1,param_2);
    goto LAB_0e0b6826;
  }
  iVar4 = FUN_0e0beb94(iVar17);
  if (iVar4 == 0) {
    switch(*(undefined1 *)(param_1 + 0x29)) {
    case 1:
      sVar1 = *(short *)(param_1 + 0x2c);
      if (*(short *)(param_1 + 0x2e) == 0) {
        if (*(char *)(param_1 + 0x34) != '\0') {
          if (*(char *)(param_1 + 0x34) == '\x01') {
            if (sVar1 == 0) {
              if ((extraout_r2_00 & 0x1f) == 0) goto LAB_0e0b65c8;
              goto LAB_0e0b65e2;
            }
          }
          else {
            if ((extraout_r2_00 & 0x1f) != 0) {
LAB_0e0b65e2:
              if (((extraout_r2_00 & 0x1f) == 2) && (*(short *)(param_1 + 0x2a) == 0)) {
                cVar14 = (char)sVar1;
                FUN_0e0bf5e8(param_1,cVar14);
                iVar4 = FUN_0e0c292c();
                *(int *)(iVar6 + iVar4) = extraout_r3;
                if (extraout_r3 == -1) goto LAB_0e0b660a;
                uVar7 = 0;
LAB_0e0b661a:
                FUN_0e0beba0(param_1,cVar14,uVar7);
              }
              goto LAB_0e0b64e6;
            }
            if (sVar1 == 0) {
LAB_0e0b65c8:
              if (*(short *)(param_1 + 0x2a) == 1) {
                bVar10 = *(byte *)(param_1 + 0x70) & 0xf7;
LAB_0e0b65d6:
                *(byte *)(param_1 + 0x70) = bVar10;
              }
              goto LAB_0e0b64e6;
            }
          }
        }
        goto LAB_0e0b64b2;
      }
      break;
    case 3:
      uVar2 = *(ushort *)(param_1 + 0x2c);
      if (*(short *)(param_1 + 0x2e) == 0) {
        sVar1 = *(short *)(param_1 + 0x2a);
        cVar14 = (char)uVar2;
        if (sVar1 != 2) {
          if (*(char *)(param_1 + 0x34) != '\0') {
            if (*(char *)(param_1 + 0x34) == '\x01') {
              if (uVar2 == 0) {
                if ((extraout_r2_00 & 0x1f) == 0) goto LAB_0e0b6676;
                goto LAB_0e0b668c;
              }
            }
            else {
              if ((extraout_r2_00 & 0x1f) != 0) {
LAB_0e0b668c:
                if (((extraout_r2_00 & 0x1f) != 2) || (sVar1 != 0)) goto LAB_0e0b64e6;
                FUN_0e0bf5c0(param_1,cVar14);
                iVar4 = FUN_0e0c292c();
                *(int *)(iVar6 + iVar4) = extraout_r3_00;
                if (extraout_r3_00 != -1) {
                  uVar7 = 1;
                  goto LAB_0e0b661a;
                }
LAB_0e0b660a:
                uVar15 = 0xffffffff;
                goto LAB_0e0b6394;
              }
              if (uVar2 == 0) {
LAB_0e0b6676:
                if (sVar1 != 1) goto LAB_0e0b64e6;
                bVar10 = *(byte *)(param_1 + 0x70) | 8;
                goto LAB_0e0b65d6;
              }
            }
          }
          goto LAB_0e0b64b2;
        }
        if (((*(byte *)(param_1 + 0x28) & 0x1f) == 0 && cVar14 == '\0') &&
           (iVar4 = FUN_0e0bebc0(*(undefined4 *)(param_1 + 0x18),uVar2 >> 8,1), iVar4 == 0)) {
          *(undefined1 *)(param_1 + 0x3d) = 1;
          goto LAB_0e0b64e6;
        }
      }
      break;
    case 5:
      if ((((0x7f < *(ushort *)(param_1 + 0x2a)) || (*(short *)(param_1 + 0x2c) != 0)) ||
          (*(short *)(param_1 + 0x2e) != 0)) || ((*(byte *)(param_1 + 0x28) & 0x1f) != 0)) break;
      if (*(char *)(param_1 + 0x34) == '\x02') goto LAB_0e0b64b2;
      if (*(int *)(*(int *)(*(int *)(param_1 + 0x18) + 0x10) + 0x80) << 0x1c < 0) {
        uVar15 = FUN_0e0bec00(*(int *)(param_1 + 0x18),(char)*(ushort *)(param_1 + 0x2a));
        if (uVar15 != 0) goto LAB_0e0b6394;
      }
      else {
        *(undefined1 *)(param_1 + 0x3d) = 1;
      }
      if ((*(char *)(param_1 + 0x34) != '\x01') || (uVar9 = 0, *(short *)(param_1 + 0x2a) != 0)) {
        uVar9 = 1;
      }
      *(undefined1 *)(param_1 + 0x34) = uVar9;
      goto LAB_0e0b64e6;
    case 9:
      uVar12 = FUN_0e0be7f0(param_1);
      uVar2 = *(ushort *)(param_1 + 0x2a);
      if (((uVar2 < 0x100) && (*(short *)(param_1 + 0x2e) == 0)) &&
         ((*(byte *)(param_1 + 0x28) & 0x1f) == 0)) {
        if ((*(char *)(param_1 + 0x34) == '\0') ||
           ((uVar2 != 0 && (iVar4 = FUN_0e0bef8c(param_1,uVar12,(char)uVar2), iVar4 == 0))))
        goto LAB_0e0b64b2;
        if ((ushort)*(byte *)(param_1 + 0x3c) != *(ushort *)(param_1 + 0x2a)) {
          uVar15 = FUN_0e0bef9a(param_1,(char)*(ushort *)(param_1 + 0x2a));
          if (uVar15 != 0) goto LAB_0e0b6394;
          if (*(short *)(param_1 + 0x2a) == 0) {
            uVar9 = 1;
          }
          else {
            uVar9 = 2;
          }
          *(undefined1 *)(param_1 + 0x34) = uVar9;
          FUN_0e0bf648(param_1,5);
        }
        goto LAB_0e0b64e6;
      }
      break;
    case 0xb:
      if (((((*(byte *)(param_1 + 0x28) & 0x1f) == 1) && (*(short *)(param_1 + 0x2e) == 0)) &&
          (*(ushort *)(param_1 + 0x2a) < 0x100)) && (*(ushort *)(param_1 + 0x2c) < 0x100)) {
        if (*(char *)(param_1 + 0x34) != '\x02') goto LAB_0e0b64b2;
        uVar15 = FUN_0e0bf410(param_1,(char)*(ushort *)(param_1 + 0x2c),
                              (char)*(ushort *)(param_1 + 0x2a));
        if (uVar15 == 0xfffffffe) {
          iVar4 = FUN_0e0c292c();
          *(undefined4 *)(iVar6 + iVar4) = 0xfffffffe;
          goto LAB_0e0b64e6;
        }
        goto LAB_0e0b6826;
      }
    }
    goto switchD_0e0b6458_caseD_2;
  }
  switch(*(undefined1 *)(param_1 + 0x29)) {
  case 0:
    sVar1 = *(short *)(param_1 + 0x2c);
    if (*(short *)(param_1 + 0x2e) != 2) break;
    if (*(char *)(param_1 + 0x34) != '\0') {
      if (*(char *)(param_1 + 0x34) != '\x01') {
        if ((extraout_r2_00 & 0x1f) == 0) {
          if (sVar1 != 0) goto LAB_0e0b64b2;
LAB_0e0b6718:
          uVar15 = *(byte *)(param_1 + 0x70) >> 2 & 2 | (*(byte *)(param_1 + 0x70) & 0x1f) >> 4;
        }
        else {
LAB_0e0b6730:
          if ((extraout_r2_00 & 0x1f) == 2) {
            uVar15 = FUN_0e0bf606(param_1,(char)sVar1);
          }
          else {
            uVar15 = 0;
          }
        }
        uVar11 = FUN_0e0be772(param_2 + 0xc);
        if (*(ushort *)(param_1 + 0x2e) <= uVar11) {
          FUN_0e0be72a(param_2 + 0xc,uVar15);
          goto LAB_0e0b64e6;
        }
        goto LAB_0e0b6746;
      }
      if (sVar1 == 0) {
        if ((extraout_r2_00 & 0x1f) == 0) goto LAB_0e0b6718;
        goto LAB_0e0b6730;
      }
    }
LAB_0e0b64b2:
    iVar4 = FUN_0e0c292c();
    uVar12 = 0xffffffff;
    goto LAB_0e0b64ba;
  case 6:
    uVar9 = (undefined1)*(ushort *)(param_1 + 0x2a);
    if ((*(byte *)(param_1 + 0x28) & 0x1f) != 0) goto LAB_0e0b677e;
    switch(*(ushort *)(param_1 + 0x2a) >> 8) {
    case 1:
      uVar2 = *(ushort *)(param_1 + 0x2e);
      uVar15 = FUN_0e0be772(param_2 + 0xc);
      if (uVar2 < uVar15) {
        uVar15 = (uint)*(ushort *)(param_1 + 0x2e);
      }
      else {
        uVar15 = FUN_0e0be772(param_2 + 0xc);
      }
      iVar4 = FUN_0e0be7f0(param_1);
      if (iVar4 == 0) {
        pbVar18 = *(byte **)(param_1 + 0x74);
      }
      else {
        if (iVar4 != 1) break;
        pbVar18 = *(byte **)(param_1 + 0x78);
      }
      if (pbVar18 != (byte *)0x0) {
        uVar11 = (uint)*pbVar18;
        if (uVar15 <= *pbVar18) {
          uVar11 = uVar15;
        }
LAB_0e0b6814:
        FUN_0e0be708(param_2 + 0xc,pbVar18,uVar11);
        goto LAB_0e0b64e6;
      }
LAB_0e0b699e:
      uVar15 = 0xffffffea;
      goto LAB_0e0b6394;
    case 2:
      uVar12 = 0;
      goto LAB_0e0b681c;
    case 3:
      iVar4 = FUN_0e0bea3c(param_1,3);
      if (iVar4 != 0) {
        iVar16 = FUN_0e0beb8a();
        uVar15 = (uint)*(ushort *)(param_1 + 0x2e);
        if (iVar16 != 0) {
          local_5c = 0;
          local_5b = *(undefined1 *)(iVar4 + 0x15);
          if ((DAT_0e0b6b64 & *(uint *)(iVar4 + 8)) == DAT_0e0b6b68) {
            uVar11 = FUN_0e0b8da4(abStack_58,0x10);
            if ((int)uVar11 < 0) break;
            local_6c = local_48;
            if (0xf < uVar11) {
              uVar11 = 0x10;
            }
            pbVar18 = local_6c;
            pbVar19 = abStack_58;
            for (uVar5 = 0; uVar5 < uVar11; uVar5 = uVar5 + 1) {
              bVar10 = *(byte *)(DAT_0e0b6b6c + (*pbVar19 & 0xf));
              *pbVar18 = *(byte *)(DAT_0e0b6b6c + (uint)(*pbVar19 >> 4));
              pbVar18[1] = bVar10;
              pbVar18 = pbVar18 + 2;
              pbVar19 = pbVar19 + 1;
            }
            local_5c = (char)uVar11 * '\x04' + 2;
          }
          else {
            local_5c = *(byte *)(iVar4 + 0x14);
            local_6c = *(byte **)(iVar4 + 0x10);
          }
          iVar4 = param_2 + 0xc;
          uVar5 = FUN_0e0be772(iVar4);
          uVar11 = (uint)local_5c;
          if (uVar15 <= local_5c) {
            uVar11 = uVar15;
          }
          if (uVar5 < uVar11) {
            uVar11 = FUN_0e0be772(iVar4);
          }
          uVar15 = uVar11;
          if (1 < uVar11) {
            uVar15 = 2;
          }
          FUN_0e0be708(iVar4,&local_5c,uVar15);
          uVar11 = uVar11 - uVar15;
          for (pbVar18 = local_6c; pbVar18 != local_6c + (uVar11 >> 1); pbVar18 = pbVar18 + 1) {
            FUN_0e0be72a(iVar4,*pbVar18);
          }
          if (-1 < (int)(uVar11 * -0x80000000)) goto LAB_0e0b64e6;
          bVar10 = local_6c[uVar11 >> 1];
          goto LAB_0e0b6920;
        }
        local_48[0] = (byte)*(undefined2 *)(iVar4 + 0x14);
        local_48[1] = (byte)((ushort)*(undefined2 *)(iVar4 + 0x14) >> 8);
        uStack_46 = **(ushort **)(iVar4 + 0x10);
        uVar11 = FUN_0e0be772(param_2 + 0xc);
        bVar20 = uVar11 <= uVar15;
LAB_0e0b686a:
        if (bVar20) {
          uVar15 = FUN_0e0be772(param_2 + 0xc);
        }
        else {
          uVar15 = (uint)*(ushort *)(param_1 + 0x2e);
        }
        pbVar18 = local_48;
        uVar11 = (uint)local_48[0];
        if (uVar15 <= local_48[0]) {
          uVar11 = uVar15;
        }
        goto LAB_0e0b6814;
      }
      break;
    case 6:
      iVar4 = FUN_0e0be7f0(param_1,&switchD_0e0b6792::switchdataD_0e0b6798,uVar9);
      piVar13 = (int *)(param_1 + 0x74);
      if (iVar4 == 0) {
        piVar13 = (int *)(param_1 + 0x78);
      }
      iVar16 = *piVar13;
      uStack_46 = 0;
      local_44 = '\0';
      local_43 = 0;
      local_42 = 0;
      local_48[0] = 10;
      local_48[1] = 6;
      iVar4 = FUN_0e0be7fa(param_1);
      if (iVar4 == 1) {
        if (iVar16 != 0) {
          uStack_46 = *(ushort *)(iVar16 + 2);
          local_44 = *(char *)(iVar16 + 4);
          local_43 = *(undefined1 *)(iVar16 + 5);
          local_42._0_3_ = CONCAT12(*(undefined1 *)(iVar16 + 0x11),*(undefined2 *)(iVar16 + 6));
          uVar2 = *(ushort *)(param_1 + 0x2e);
          uVar15 = FUN_0e0be772(param_2 + 0xc);
          bVar20 = uVar15 <= uVar2;
          goto LAB_0e0b686a;
        }
        goto LAB_0e0b699e;
      }
      break;
    case 7:
      uVar12 = 1;
LAB_0e0b681c:
      uVar15 = FUN_0e0b61c0(param_1,param_2,uVar9,uVar12);
LAB_0e0b6826:
      if (uVar15 != 0) {
LAB_0e0b6394:
        FUN_0e0b5e40(param_2);
        return uVar15;
      }
      goto LAB_0e0b64e6;
    case 0xf:
      iVar4 = FUN_0e0be7f0(param_1,&switchD_0e0b6792::switchdataD_0e0b6798,uVar9);
      if (iVar4 == 0) {
        iVar4 = *(int *)(param_1 + 0x74);
      }
      else {
        if (iVar4 != 1) break;
        iVar4 = *(int *)(param_1 + 0x78);
      }
      if (iVar4 == 0) goto LAB_0e0b699e;
      if (0x200 < *(ushort *)(iVar4 + 2)) {
        local_48[0] = (byte)DAT_0e0b6b70;
        local_48[1] = (byte)((uint)DAT_0e0b6b70 >> 8);
        uStack_46 = (ushort)((uint)DAT_0e0b6b70 >> 0x10);
        local_44 = '\0';
        puVar8 = *(undefined4 **)(param_1 + 0x50);
        if ((undefined4 *)(param_1 + 0x50) != puVar8) {
          for (; puVar8 != (undefined4 *)0x0; puVar8 = (undefined4 *)*puVar8) {
            if (*(char *)((int)puVar8 + 0x15) == '\x0f') {
              uStack_46 = *(byte *)(puVar8 + 5) + uStack_46;
              local_44 = local_44 + '\x01';
            }
            if (puVar8 == *(undefined4 **)(param_1 + 0x54)) break;
          }
        }
        iVar4 = param_2 + 0xc;
        uVar11 = FUN_0e0be772(iVar4);
        uVar15 = (uint)uStack_46;
        if ((uint)*(ushort *)(param_1 + 0x2e) <= (uint)uStack_46) {
          uVar15 = (uint)*(ushort *)(param_1 + 0x2e);
        }
        if (uVar11 < uVar15) {
          uVar15 = FUN_0e0be772(iVar4);
        }
        uVar11 = (uint)local_48[0];
        if (uVar15 <= local_48[0]) {
          uVar11 = uVar15;
        }
        FUN_0e0be708(iVar4,local_48,uVar11);
        if (uVar15 < 6) {
          uVar15 = 0;
        }
        else {
          uVar15 = uVar15 - 5;
        }
        if ((uVar15 != 0) &&
           (piVar13 = *(int **)(param_1 + 0x50), piVar13 != (undefined4 *)(param_1 + 0x50))) {
          for (; piVar13 != (int *)0x0; piVar13 = (int *)*piVar13) {
            if (*(char *)((int)piVar13 + 0x15) == '\x0f') {
              uVar11 = (uint)*(byte *)(piVar13 + 5);
              if (uVar15 <= *(byte *)(piVar13 + 5)) {
                uVar11 = uVar15;
              }
              FUN_0e0be708(iVar4,piVar13[4],uVar11);
              if (uVar15 < *(byte *)(piVar13 + 5)) {
                uVar15 = 0;
              }
              else {
                uVar15 = uVar15 - *(byte *)(piVar13 + 5);
              }
              if (uVar15 == 0) break;
            }
            if ((int *)*(int *)(param_1 + 0x54) == piVar13) break;
          }
        }
        goto LAB_0e0b64e6;
      }
    }
    break;
  case 8:
    bVar10 = *(byte *)(param_1 + 0x3c);
    if (*(char *)(param_1 + 0x34) == '\0') goto LAB_0e0b64b2;
LAB_0e0b6ad6:
    if (*(short *)(param_1 + 0x2e) != 1) break;
    uVar15 = FUN_0e0be772(param_2 + 0xc);
    if (*(ushort *)(param_1 + 0x2e) <= uVar15) {
LAB_0e0b6920:
      FUN_0e0be71a(param_2 + 0xc,bVar10);
      goto LAB_0e0b64e6;
    }
LAB_0e0b6746:
    iVar4 = FUN_0e0c292c();
    uVar12 = 0xfffffff4;
    goto LAB_0e0b64ba;
  case 10:
    if (((*(byte *)(param_1 + 0x28) & 0x1f) != 1) || (iVar4 = FUN_0e0bef68(param_1), iVar4 == 0))
    goto LAB_0e0b64b2;
    uVar15 = (uint)*(ushort *)(param_1 + 0x2c);
    if ((uVar15 < 0x100) && ((uVar15 <= *(byte *)(*(int *)(iVar4 + 4) + 4) && (uVar15 < 0x10)))) {
      bVar10 = *(byte *)(uVar15 + param_1 + 0x3e);
      goto LAB_0e0b6ad6;
    }
  }
switchD_0e0b6458_caseD_2:
  iVar4 = FUN_0e0c292c();
  uVar12 = 0xffffff7a;
LAB_0e0b64ba:
  *(undefined4 *)(iVar6 + iVar4) = uVar12;
LAB_0e0b64e6:
  iVar4 = FUN_0e0c292c();
  if (*(int *)(iVar6 + iVar4) == 0) {
    *(undefined4 *)(param_1 + 0x30) = 1;
    iVar6 = FUN_0e0beb94(iVar17);
    if ((iVar6 == 0) && (*(short *)(param_1 + 0x2e) != 0)) {
      do {
        param_2 = FUN_0e0be6c6(0,param_2);
        if (param_2 == 0) goto LAB_0e0b63c2;
      } while (-1 < (int)((uint)*(byte *)(param_2 + 0x19) << 0x1d));
    }
    if ((*(byte *)(param_2 + 0x18) & 0x7f) != 0) {
      return 0xffffffea;
    }
    if ((int)((uint)*(byte *)(param_2 + 0x18) << 0x18) < 0) {
      iVar17 = FUN_0e0be8b0();
      if (iVar17 != 0) {
        return 0xffffffff;
      }
      iVar6 = *(int *)(param_1 + 0x74);
      uVar2 = *(ushort *)(param_2 + 0x10);
      uVar3 = *(ushort *)(param_1 + 0x2e);
      iVar17 = FUN_0e0be7f0(param_1);
      if (iVar17 == 0) {
        uVar15 = (uint)*(byte *)(iVar6 + 7);
      }
      else {
        uVar15 = (uint)(iVar17 == 1) * 0x40;
      }
      if (*(short *)(param_2 + 0x10) != 0) {
        uVar11 = (uint)uVar2;
        if ((uint)uVar3 <= (uint)uVar2) {
          uVar11 = (uint)uVar3;
        }
        if (((uVar11 < *(ushort *)(param_1 + 0x2e)) && (uVar11 == uVar15 * (uVar11 / uVar15))) &&
           (*(char *)(param_2 + 0x18) < '\0')) {
          *(byte *)(param_2 + 0x19) = *(byte *)(param_2 + 0x19) | 8;
        }
      }
    }
    iVar17 = *(int *)(param_1 + 0x18);
    iVar4 = *(int *)(iVar17 + 8);
    (**(code **)(iVar4 + 0x3c))();
    iVar6 = FUN_0e0bf9d2(*(undefined4 *)(iVar17 + 0x10));
    if ((iVar6 == 0) || (*(char *)(param_2 + 0x18) == '\0')) {
      uVar15 = 0xffffffff;
    }
    else {
      iVar6 = FUN_0e0bfa0c(iVar17);
      if ((iVar6 == 0) || (-1 < (int)((uint)*(byte *)(iVar6 + 0x14) << 0x1f))) {
        uVar15 = 0xffffffed;
      }
      else {
        *(byte *)(param_2 + 0x19) = *(byte *)(param_2 + 0x19) & 0xfe;
        uVar15 = (**(code **)(iVar4 + 4))(iVar17,iVar6,param_2);
      }
    }
    (**(code **)(iVar4 + 0x40))(iVar17);
    return uVar15;
  }
LAB_0e0b63be:
  FUN_0e0b5e40(param_2);
LAB_0e0b63c2:
  iVar17 = FUN_0e0beb94(iVar17);
  if ((iVar17 == 0) && (*(short *)(param_1 + 0x2e) != 0)) {
    iVar17 = (uint)(param_3 != 0xfffffff4) << 7;
  }
  else {
    iVar17 = 0x80;
  }
  uVar15 = FUN_0e0bfcb6(*(undefined4 *)(param_1 + 0x18),iVar17);
  *(undefined4 *)(param_1 + 0x30) = 0;
  return uVar15;
}

