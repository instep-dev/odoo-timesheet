# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name' : 'Timesheet Employee',
    'version': '1.2',
    'category': 'General',
    'depends' : [],
    'description': """
Timesheet Employee
===============================================

This module allos to manage employee timesheet such as activity and attendance in Instep 
    """,
    'data': [
        'data/res_group.xml',
        'security/ir.model.access.csv',
        'security/security.xml',
        'views/project.xml',
        'views/stage.xml',
        'views/timesheet.xml',
        'views/stagetime.xml',
        'views/dolist.xml',
        'views/report.xml',
        'views/requirement.xml',
        'views/menu.xml',
        'data/data.xml',
        'data/datatime.xml',
       
    ],
    'depends':['base','mail'],
    'demo': [],
    'installable': True,
    'author': 'Odoo S.A.',
    'license': 'LGPL-3',
}

