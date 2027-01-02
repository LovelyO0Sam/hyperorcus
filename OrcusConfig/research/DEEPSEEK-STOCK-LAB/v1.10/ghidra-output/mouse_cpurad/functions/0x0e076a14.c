
uint FUN_0e076a14(int param_1,int param_2,uint param_3)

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
    if ((bVar10 & 1) != 0) goto LAB_0e076a64;
    if (-1 < (int)((uint)bVar10 << 0x1d)) goto LAB_0e076a76;
    if (uVar11 == 0) goto LAB_0e076a48;
LAB_0e07722e:
    if (uVar11 == 0x80) {
      FUN_0e075fbc(param_2);
      if (*(int *)(param_1 + 0x30) != 1) {
        return 0;
      }
      if (*(char *)(param_1 + 0x3d) == '\0') {
        return 0;
      }
      uVar15 = 0;
      if (*(char *)(param_1 + 0x29) == '\x05') {
        uVar15 = FUN_0e081aae(*(undefined4 *)(param_1 + 0x18),(char)*(undefined2 *)(param_1 + 0x2a))
        ;
      }
      if ((*(char *)(param_1 + 0x29) == '\x03') && (*(short *)(param_1 + 0x2a) == 2)) {
        uVar15 = FUN_0e081a6e(*(undefined4 *)(param_1 + 0x18),*(ushort *)(param_1 + 0x2c) >> 8,0);
      }
      *(undefined1 *)(param_1 + 0x3d) = 0;
      return uVar15;
    }
    goto LAB_0e076a76;
  }
  if ((bVar10 & 1) == 0) {
    if (param_3 != 0xffffff8f) {
      FUN_0e075fbc(param_2);
      return param_3;
    }
    goto LAB_0e076a48;
  }
LAB_0e076a64:
  if (uVar11 != 0) {
    if (-1 < (int)((uint)bVar10 << 0x1d)) goto LAB_0e076a76;
    goto LAB_0e07722e;
  }
  if (*(ushort *)(param_2 + 0x10) < 8) goto LAB_0e076a72;
  puVar8 = *(undefined4 **)(param_2 + 0xc);
  *(undefined4 *)(param_1 + 0x28) = *puVar8;
  *(undefined4 *)(param_1 + 0x2c) = puVar8[1];
  sVar1 = *(short *)(param_1 + 0x2e);
  if (*(int *)(param_2 + 4) == 0) goto LAB_0e076a72;
  uVar21 = FUN_0e081a42(iVar17);
  param_2 = (int)((ulonglong)uVar21 >> 0x20);
  if ((int)uVar21 != 0) {
    if (sVar1 != 0) {
      bVar10 = *(byte *)(extraout_r2 + 0x19);
      goto LAB_0e076aac;
    }
    goto LAB_0e076a72;
  }
  bVar10 = *(byte *)(extraout_r2 + 0x19);
  if (sVar1 == 0) {
    bVar10 = bVar10 & 4;
  }
  else {
LAB_0e076aac:
    bVar10 = bVar10 & 2;
  }
  if (bVar10 == 0) goto LAB_0e076a72;
  param_2 = FUN_0e08144e(0);
  if (param_2 == 0) goto LAB_0e076a76;
  iVar4 = FUN_0e0887ac();
  iVar6 = DAT_0e076da4;
  bVar10 = *(byte *)(param_1 + 0x28);
  *(undefined4 *)(iVar4 + DAT_0e076da4) = 0;
  if ((bVar10 & 0x60) != 0) {
    if ((bVar10 & 0x7f) >> 5 == 3) goto switchD_0e076b0c_caseD_2;
LAB_0e076e32:
    uVar15 = FUN_0e076970(param_1,param_2);
    goto LAB_0e076eda;
  }
  iVar4 = FUN_0e081a42(iVar17);
  if (iVar4 == 0) {
    switch(*(undefined1 *)(param_1 + 0x29)) {
    case 1:
      sVar1 = *(short *)(param_1 + 0x2c);
      if (*(short *)(param_1 + 0x2e) == 0) {
        if (*(char *)(param_1 + 0x34) != '\0') {
          if (*(char *)(param_1 + 0x34) == '\x01') {
            if (sVar1 == 0) {
              if ((extraout_r2_00 & 0x1f) == 0) goto LAB_0e076c7c;
              goto LAB_0e076c96;
            }
          }
          else {
            if ((extraout_r2_00 & 0x1f) != 0) {
LAB_0e076c96:
              if (((extraout_r2_00 & 0x1f) == 2) && (*(short *)(param_1 + 0x2a) == 0)) {
                cVar14 = (char)sVar1;
                FUN_0e082496(param_1,cVar14);
                iVar4 = FUN_0e0887ac();
                *(int *)(iVar6 + iVar4) = extraout_r3;
                if (extraout_r3 == -1) goto LAB_0e076cbe;
                uVar7 = 0;
LAB_0e076cce:
                FUN_0e081a4e(param_1,cVar14,uVar7);
              }
              goto LAB_0e076b9a;
            }
            if (sVar1 == 0) {
LAB_0e076c7c:
              if (*(short *)(param_1 + 0x2a) == 1) {
                bVar10 = *(byte *)(param_1 + 0x70) & 0xf7;
LAB_0e076c8a:
                *(byte *)(param_1 + 0x70) = bVar10;
              }
              goto LAB_0e076b9a;
            }
          }
        }
        goto LAB_0e076b66;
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
                if ((extraout_r2_00 & 0x1f) == 0) goto LAB_0e076d2a;
                goto LAB_0e076d40;
              }
            }
            else {
              if ((extraout_r2_00 & 0x1f) != 0) {
LAB_0e076d40:
                if (((extraout_r2_00 & 0x1f) != 2) || (sVar1 != 0)) goto LAB_0e076b9a;
                FUN_0e08246e(param_1,cVar14);
                iVar4 = FUN_0e0887ac();
                *(int *)(iVar6 + iVar4) = extraout_r3_00;
                if (extraout_r3_00 != -1) {
                  uVar7 = 1;
                  goto LAB_0e076cce;
                }
LAB_0e076cbe:
                uVar15 = 0xffffffff;
                goto LAB_0e076a48;
              }
              if (uVar2 == 0) {
LAB_0e076d2a:
                if (sVar1 != 1) goto LAB_0e076b9a;
                bVar10 = *(byte *)(param_1 + 0x70) | 8;
                goto LAB_0e076c8a;
              }
            }
          }
          goto LAB_0e076b66;
        }
        if (((*(byte *)(param_1 + 0x28) & 0x1f) == 0 && cVar14 == '\0') &&
           (iVar4 = FUN_0e081a6e(*(undefined4 *)(param_1 + 0x18),uVar2 >> 8,1), iVar4 == 0)) {
          *(undefined1 *)(param_1 + 0x3d) = 1;
          goto LAB_0e076b9a;
        }
      }
      break;
    case 5:
      if ((((0x7f < *(ushort *)(param_1 + 0x2a)) || (*(short *)(param_1 + 0x2c) != 0)) ||
          (*(short *)(param_1 + 0x2e) != 0)) || ((*(byte *)(param_1 + 0x28) & 0x1f) != 0)) break;
      if (*(char *)(param_1 + 0x34) == '\x02') goto LAB_0e076b66;
      if (*(int *)(*(int *)(*(int *)(param_1 + 0x18) + 0x10) + 0x80) << 0x1c < 0) {
        uVar15 = FUN_0e081aae(*(int *)(param_1 + 0x18),(char)*(ushort *)(param_1 + 0x2a));
        if (uVar15 != 0) goto LAB_0e076a48;
      }
      else {
        *(undefined1 *)(param_1 + 0x3d) = 1;
      }
      if ((*(char *)(param_1 + 0x34) != '\x01') || (uVar9 = 0, *(short *)(param_1 + 0x2a) != 0)) {
        uVar9 = 1;
      }
      *(undefined1 *)(param_1 + 0x34) = uVar9;
      goto LAB_0e076b9a;
    case 9:
      uVar12 = FUN_0e08169e(param_1);
      uVar2 = *(ushort *)(param_1 + 0x2a);
      if (((uVar2 < 0x100) && (*(short *)(param_1 + 0x2e) == 0)) &&
         ((*(byte *)(param_1 + 0x28) & 0x1f) == 0)) {
        if ((*(char *)(param_1 + 0x34) == '\0') ||
           ((uVar2 != 0 && (iVar4 = FUN_0e081e3a(param_1,uVar12,(char)uVar2), iVar4 == 0))))
        goto LAB_0e076b66;
        if ((ushort)*(byte *)(param_1 + 0x3c) != *(ushort *)(param_1 + 0x2a)) {
          uVar15 = FUN_0e081e48(param_1,(char)*(ushort *)(param_1 + 0x2a));
          if (uVar15 != 0) goto LAB_0e076a48;
          if (*(short *)(param_1 + 0x2a) == 0) {
            uVar9 = 1;
          }
          else {
            uVar9 = 2;
          }
          *(undefined1 *)(param_1 + 0x34) = uVar9;
          FUN_0e0824f6(param_1,5);
        }
        goto LAB_0e076b9a;
      }
      break;
    case 0xb:
      if (((((*(byte *)(param_1 + 0x28) & 0x1f) == 1) && (*(short *)(param_1 + 0x2e) == 0)) &&
          (*(ushort *)(param_1 + 0x2a) < 0x100)) && (*(ushort *)(param_1 + 0x2c) < 0x100)) {
        if (*(char *)(param_1 + 0x34) != '\x02') goto LAB_0e076b66;
        uVar15 = FUN_0e0822be(param_1,(char)*(ushort *)(param_1 + 0x2c),
                              (char)*(ushort *)(param_1 + 0x2a));
        if (uVar15 == 0xfffffffe) {
          iVar4 = FUN_0e0887ac();
          *(undefined4 *)(iVar6 + iVar4) = 0xfffffffe;
          goto LAB_0e076b9a;
        }
        goto LAB_0e076eda;
      }
    }
    goto switchD_0e076b0c_caseD_2;
  }
  switch(*(undefined1 *)(param_1 + 0x29)) {
  case 0:
    sVar1 = *(short *)(param_1 + 0x2c);
    if (*(short *)(param_1 + 0x2e) != 2) break;
    if (*(char *)(param_1 + 0x34) != '\0') {
      if (*(char *)(param_1 + 0x34) != '\x01') {
        if ((extraout_r2_00 & 0x1f) == 0) {
          if (sVar1 != 0) goto LAB_0e076b66;
LAB_0e076dcc:
          uVar15 = *(byte *)(param_1 + 0x70) >> 2 & 2 | (*(byte *)(param_1 + 0x70) & 0x1f) >> 4;
        }
        else {
LAB_0e076de4:
          if ((extraout_r2_00 & 0x1f) == 2) {
            uVar15 = FUN_0e0824b4(param_1,(char)sVar1);
          }
          else {
            uVar15 = 0;
          }
        }
        uVar11 = FUN_0e0814fa(param_2 + 0xc);
        if (*(ushort *)(param_1 + 0x2e) <= uVar11) {
          FUN_0e0814b2(param_2 + 0xc,uVar15);
          goto LAB_0e076b9a;
        }
        goto LAB_0e076dfa;
      }
      if (sVar1 == 0) {
        if ((extraout_r2_00 & 0x1f) == 0) goto LAB_0e076dcc;
        goto LAB_0e076de4;
      }
    }
LAB_0e076b66:
    iVar4 = FUN_0e0887ac();
    uVar12 = 0xffffffff;
    goto LAB_0e076b6e;
  case 6:
    uVar9 = (undefined1)*(ushort *)(param_1 + 0x2a);
    if ((*(byte *)(param_1 + 0x28) & 0x1f) != 0) goto LAB_0e076e32;
    switch(*(ushort *)(param_1 + 0x2a) >> 8) {
    case 1:
      uVar2 = *(ushort *)(param_1 + 0x2e);
      uVar15 = FUN_0e0814fa(param_2 + 0xc);
      if (uVar2 < uVar15) {
        uVar15 = (uint)*(ushort *)(param_1 + 0x2e);
      }
      else {
        uVar15 = FUN_0e0814fa(param_2 + 0xc);
      }
      iVar4 = FUN_0e08169e(param_1);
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
LAB_0e076ec8:
        FUN_0e081490(param_2 + 0xc,pbVar18,uVar11);
        goto LAB_0e076b9a;
      }
LAB_0e077052:
      uVar15 = 0xffffffea;
      goto LAB_0e076a48;
    case 2:
      uVar12 = 0;
      goto LAB_0e076ed0;
    case 3:
      iVar4 = FUN_0e0818ea(param_1,3);
      if (iVar4 != 0) {
        iVar16 = FUN_0e081a38();
        uVar15 = (uint)*(ushort *)(param_1 + 0x2e);
        if (iVar16 != 0) {
          local_5c = 0;
          local_5b = *(undefined1 *)(iVar4 + 0x15);
          if ((DAT_0e077218 & *(uint *)(iVar4 + 8)) == DAT_0e07721c) {
            uVar11 = FUN_0e079b48(abStack_58,0x10);
            if ((int)uVar11 < 0) break;
            local_6c = local_48;
            if (0xf < uVar11) {
              uVar11 = 0x10;
            }
            pbVar18 = local_6c;
            pbVar19 = abStack_58;
            for (uVar5 = 0; uVar5 < uVar11; uVar5 = uVar5 + 1) {
              bVar10 = *(byte *)(DAT_0e077220 + (*pbVar19 & 0xf));
              *pbVar18 = *(byte *)(DAT_0e077220 + (uint)(*pbVar19 >> 4));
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
          uVar5 = FUN_0e0814fa(iVar4);
          uVar11 = (uint)local_5c;
          if (uVar15 <= local_5c) {
            uVar11 = uVar15;
          }
          if (uVar5 < uVar11) {
            uVar11 = FUN_0e0814fa(iVar4);
          }
          uVar15 = uVar11;
          if (1 < uVar11) {
            uVar15 = 2;
          }
          FUN_0e081490(iVar4,&local_5c,uVar15);
          uVar11 = uVar11 - uVar15;
          for (pbVar18 = local_6c; pbVar18 != local_6c + (uVar11 >> 1); pbVar18 = pbVar18 + 1) {
            FUN_0e0814b2(iVar4,*pbVar18);
          }
          if (-1 < (int)(uVar11 * -0x80000000)) goto LAB_0e076b9a;
          bVar10 = local_6c[uVar11 >> 1];
          goto LAB_0e076fd4;
        }
        local_48[0] = (byte)*(undefined2 *)(iVar4 + 0x14);
        local_48[1] = (byte)((ushort)*(undefined2 *)(iVar4 + 0x14) >> 8);
        uStack_46 = **(ushort **)(iVar4 + 0x10);
        uVar11 = FUN_0e0814fa(param_2 + 0xc);
        bVar20 = uVar11 <= uVar15;
LAB_0e076f1e:
        if (bVar20) {
          uVar15 = FUN_0e0814fa(param_2 + 0xc);
        }
        else {
          uVar15 = (uint)*(ushort *)(param_1 + 0x2e);
        }
        pbVar18 = local_48;
        uVar11 = (uint)local_48[0];
        if (uVar15 <= local_48[0]) {
          uVar11 = uVar15;
        }
        goto LAB_0e076ec8;
      }
      break;
    case 6:
      iVar4 = FUN_0e08169e(param_1,&switchD_0e076e46::switchdataD_0e076e4c,uVar9);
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
      iVar4 = FUN_0e0816a8(param_1);
      if (iVar4 == 1) {
        if (iVar16 != 0) {
          uStack_46 = *(ushort *)(iVar16 + 2);
          local_44 = *(char *)(iVar16 + 4);
          local_43 = *(undefined1 *)(iVar16 + 5);
          local_42._0_3_ = CONCAT12(*(undefined1 *)(iVar16 + 0x11),*(undefined2 *)(iVar16 + 6));
          uVar2 = *(ushort *)(param_1 + 0x2e);
          uVar15 = FUN_0e0814fa(param_2 + 0xc);
          bVar20 = uVar15 <= uVar2;
          goto LAB_0e076f1e;
        }
        goto LAB_0e077052;
      }
      break;
    case 7:
      uVar12 = 1;
LAB_0e076ed0:
      uVar15 = FUN_0e076874(param_1,param_2,uVar9,uVar12);
LAB_0e076eda:
      if (uVar15 != 0) {
LAB_0e076a48:
        FUN_0e075fbc(param_2);
        return uVar15;
      }
      goto LAB_0e076b9a;
    case 0xf:
      iVar4 = FUN_0e08169e(param_1,&switchD_0e076e46::switchdataD_0e076e4c,uVar9);
      if (iVar4 == 0) {
        iVar4 = *(int *)(param_1 + 0x74);
      }
      else {
        if (iVar4 != 1) break;
        iVar4 = *(int *)(param_1 + 0x78);
      }
      if (iVar4 == 0) goto LAB_0e077052;
      if (0x200 < *(ushort *)(iVar4 + 2)) {
        local_48[0] = (byte)DAT_0e077224;
        local_48[1] = (byte)((uint)DAT_0e077224 >> 8);
        uStack_46 = (ushort)((uint)DAT_0e077224 >> 0x10);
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
        uVar11 = FUN_0e0814fa(iVar4);
        uVar15 = (uint)uStack_46;
        if ((uint)*(ushort *)(param_1 + 0x2e) <= (uint)uStack_46) {
          uVar15 = (uint)*(ushort *)(param_1 + 0x2e);
        }
        if (uVar11 < uVar15) {
          uVar15 = FUN_0e0814fa(iVar4);
        }
        uVar11 = (uint)local_48[0];
        if (uVar15 <= local_48[0]) {
          uVar11 = uVar15;
        }
        FUN_0e081490(iVar4,local_48,uVar11);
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
              FUN_0e081490(iVar4,piVar13[4],uVar11);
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
        goto LAB_0e076b9a;
      }
    }
    break;
  case 8:
    bVar10 = *(byte *)(param_1 + 0x3c);
    if (*(char *)(param_1 + 0x34) == '\0') goto LAB_0e076b66;
LAB_0e07718a:
    if (*(short *)(param_1 + 0x2e) != 1) break;
    uVar15 = FUN_0e0814fa(param_2 + 0xc);
    if (*(ushort *)(param_1 + 0x2e) <= uVar15) {
LAB_0e076fd4:
      FUN_0e0814a2(param_2 + 0xc,bVar10);
      goto LAB_0e076b9a;
    }
LAB_0e076dfa:
    iVar4 = FUN_0e0887ac();
    uVar12 = 0xfffffff4;
    goto LAB_0e076b6e;
  case 10:
    if (((*(byte *)(param_1 + 0x28) & 0x1f) != 1) || (iVar4 = FUN_0e081e16(param_1), iVar4 == 0))
    goto LAB_0e076b66;
    uVar15 = (uint)*(ushort *)(param_1 + 0x2c);
    if ((uVar15 < 0x100) && ((uVar15 <= *(byte *)(*(int *)(iVar4 + 4) + 4) && (uVar15 < 0x10)))) {
      bVar10 = *(byte *)(uVar15 + param_1 + 0x3e);
      goto LAB_0e07718a;
    }
  }
switchD_0e076b0c_caseD_2:
  iVar4 = FUN_0e0887ac();
  uVar12 = 0xffffff7a;
LAB_0e076b6e:
  *(undefined4 *)(iVar6 + iVar4) = uVar12;
LAB_0e076b9a:
  iVar4 = FUN_0e0887ac();
  if (*(int *)(iVar6 + iVar4) == 0) {
    *(undefined4 *)(param_1 + 0x30) = 1;
    iVar6 = FUN_0e081a42(iVar17);
    if ((iVar6 == 0) && (*(short *)(param_1 + 0x2e) != 0)) {
      do {
        param_2 = FUN_0e08144e(0,param_2);
        if (param_2 == 0) goto LAB_0e076a76;
      } while (-1 < (int)((uint)*(byte *)(param_2 + 0x19) << 0x1d));
    }
    if ((*(byte *)(param_2 + 0x18) & 0x7f) != 0) {
      return 0xffffffea;
    }
    if ((int)((uint)*(byte *)(param_2 + 0x18) << 0x18) < 0) {
      iVar17 = FUN_0e08175e();
      if (iVar17 != 0) {
        return 0xffffffff;
      }
      iVar6 = *(int *)(param_1 + 0x74);
      uVar2 = *(ushort *)(param_2 + 0x10);
      uVar3 = *(ushort *)(param_1 + 0x2e);
      iVar17 = FUN_0e08169e(param_1);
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
    iVar6 = FUN_0e082880(*(undefined4 *)(iVar17 + 0x10));
    if ((iVar6 == 0) || (*(char *)(param_2 + 0x18) == '\0')) {
      uVar15 = 0xffffffff;
    }
    else {
      iVar6 = FUN_0e0828ba(iVar17);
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
LAB_0e076a72:
  FUN_0e075fbc(param_2);
LAB_0e076a76:
  iVar17 = FUN_0e081a42(iVar17);
  if ((iVar17 == 0) && (*(short *)(param_1 + 0x2e) != 0)) {
    iVar17 = (uint)(param_3 != 0xfffffff4) << 7;
  }
  else {
    iVar17 = 0x80;
  }
  uVar15 = FUN_0e082b64(*(undefined4 *)(param_1 + 0x18),iVar17);
  *(undefined4 *)(param_1 + 0x30) = 0;
  return uVar15;
}

